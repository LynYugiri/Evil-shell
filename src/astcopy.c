// vim: set sw=8 ts=8 et:
#include "astcopy.h"

static char* nullable copy_str(arena* nonnull a, const char* nullable s)
{
        return s ? arena_strdup(a, s) : NULL;
}

static command* nullable copy_command(arena* nonnull a, const command* nullable c);
static word* nullable copy_word(arena* nonnull a, const word* nullable w);
static word_list* nullable copy_word_list(arena* nonnull a, const word_list* nullable wl);
static cond_node* nullable copy_cond(arena* nonnull a, const cond_node* nullable n);
static redirect* nullable copy_redirect(arena* nonnull a, const redirect* nullable r);
static case_clause* nullable copy_case_clause(arena* nonnull a, const case_clause* nullable cl);

static word_part* nullable copy_word_part(arena* nonnull a, const word_part* nullable p)
{
        if (!p)
                return NULL;
        word_part* nonnull d = arena_alloc(a, sizeof(*d));
        *d = *p;
        d->next = copy_word_part(a, p->next);
        switch (p->type) {
        case WE_LITERAL:
                d->u.lit.text = arena_strndup(a, p->u.lit.text, p->u.lit.len);
                break;
        case WE_PARAM:
                d->u.param.text = arena_strndup(a, p->u.param.text, p->u.param.len);
                d->u.param.name = arena_strdup(a, p->u.param.name);
                d->u.param.sub = copy_str(a, p->u.param.sub);
                d->u.param.argword = copy_word(a, p->u.param.argword);
                d->u.param.replword = copy_word(a, p->u.param.replword);
                break;
        case WE_ARITH:
                d->u.arith.text = arena_strndup(a, p->u.arith.text, p->u.arith.len);
                break;
        case WE_CMDSUB:
        case WE_BACKTICK:
                d->u.cmdsub.ast = copy_command(a, p->u.cmdsub.ast);
                break;
        case WE_PROCSUB:
                d->u.procsub.ast = copy_command(a, p->u.procsub.ast);
                break;
        case WE_ANSI_C:
                d->u.ansi_c.text = arena_strdup(a, p->u.ansi_c.text);
                break;
        case WE_TILDE:
                d->u.tilde.text = arena_strdup(a, p->u.tilde.text);
                break;
        }
        return d;
}

static word* nullable copy_word(arena* nonnull a, const word* nullable w)
{
        if (!w)
                return NULL;
        word* nonnull d = arena_alloc(a, sizeof(*d));
        *d = *w;
        d->text = arena_strdup(a, w->text);
        d->alt_next = copy_word(a, w->alt_next);
        d->parts = copy_word_part(a, w->parts);
        d->assign_rhs = copy_word(a, w->assign_rhs);
        return d;
}

static word_list* nullable copy_word_list(arena* nonnull a, const word_list* nullable wl)
{
        if (!wl)
                return NULL;
        word_list* nonnull d = arena_alloc(a, sizeof(*d));
        d->w = copy_word(a, wl->w);
        d->next = copy_word_list(a, wl->next);
        return d;
}

static cond_node* nullable copy_cond(arena* nonnull a, const cond_node* nullable n)
{
        if (!n)
                return NULL;
        cond_node* nonnull d = arena_alloc(a, sizeof(*d));
        *d = *n;
        switch (n->type) {
        case COND_AND:
        case COND_OR:
                d->u.chain.v = arena_alloc(a, n->u.chain.n * sizeof(*d->u.chain.v));
                for (size_t i = 0; i < n->u.chain.n; i++)
                        d->u.chain.v[i] = copy_cond(a, n->u.chain.v[i]);
                break;
        case COND_NOT:
                d->u.not_.kid = copy_cond(a, n->u.not_.kid);
                break;
        case COND_WORD:
                d->u.word.w = copy_word(a, n->u.word.w);
                break;
        case COND_UNARY:
                d->u.unary.op = arena_strdup(a, n->u.unary.op);
                d->u.unary.arg = copy_word(a, n->u.unary.arg);
                break;
        case COND_BINARY:
                d->u.binary.lhs = copy_word(a, n->u.binary.lhs);
                d->u.binary.op = arena_strdup(a, n->u.binary.op);
                d->u.binary.rhs = copy_word(a, n->u.binary.rhs);
                break;
        }
        return d;
}

static redirect* nullable copy_redirect(arena* nonnull a, const redirect* nullable r)
{
        if (!r)
                return NULL;
        redirect* nonnull d = arena_alloc(a, sizeof(*d));
        *d = *r;
        d->fd_var = copy_str(a, r->fd_var);
        d->target = copy_word(a, r->target);
        d->hdoc_body = copy_str(a, r->hdoc_body);
        d->hdoc_ir = copy_word(a, r->hdoc_ir);
        d->hdoc_err = copy_str(a, r->hdoc_err);
        d->next = copy_redirect(a, r->next);
        return d;
}

redirect* nullable astcopy_redirects(arena* nonnull a, const redirect* nullable r)
{
        return copy_redirect(a, r);
}

static elem* nullable copy_elem(arena* nonnull a, const elem* nullable e)
{
        if (!e)
                return NULL;
        elem* nonnull d = arena_alloc(a, sizeof(*d));
        *d = *e;
        if (e->type == ELEM_WORD) {
                d->u.w = copy_word(a, e->u.w);
        } else {
                d->u.arr.name = arena_strdup(a, e->u.arr.name);
                d->u.arr.values = copy_word_list(a, e->u.arr.values);
        }
        d->next = copy_elem(a, e->next);
        return d;
}

static case_clause* nullable copy_case_clause(arena* nonnull a, const case_clause* nullable cl)
{
        if (!cl)
                return NULL;
        case_clause* nonnull d = arena_alloc(a, sizeof(*d));
        *d = *cl;
        d->patterns = copy_word_list(a, cl->patterns);
        d->body = copy_command(a, cl->body);
        d->next = copy_case_clause(a, cl->next);
        return d;
}

static command* nullable copy_command(arena* nonnull a, const command* nullable c)
{
        if (!c)
                return NULL;
        command* nonnull d = arena_alloc(a, sizeof(*d));
        *d = *c;
        d->src_text = copy_str(a, c->src_text);
        d->redirs = copy_redirect(a, c->redirs);
        switch (c->type) {
        case CMD_SIMPLE:
                d->u.simple.elems = copy_elem(a, c->u.simple.elems);
                break;
        case CMD_PIPELINE: {
                int n = c->u.pipeline.n;
                d->u.pipeline.cmds = arena_alloc(a, (size_t)n * sizeof(*d->u.pipeline.cmds));
                for (int i = 0; i < n; i++)
                        d->u.pipeline.cmds[i] = copy_command(a, c->u.pipeline.cmds[i]);
                d->u.pipeline.pipe_amp = arena_alloc(a, (size_t)n);
                memcpy(d->u.pipeline.pipe_amp, c->u.pipeline.pipe_amp, (size_t)n);
                break;
        }
        case CMD_ANDOR:
                d->u.andor.cmds = arena_alloc(a, c->u.andor.n * sizeof(*d->u.andor.cmds));
                for (size_t i = 0; i < c->u.andor.n; i++)
                        d->u.andor.cmds[i] = copy_command(a, c->u.andor.cmds[i]);
                d->u.andor.ops = arena_alloc(a, (c->u.andor.n - 1) * sizeof(*d->u.andor.ops));
                memcpy(d->u.andor.ops, c->u.andor.ops,
                       (c->u.andor.n - 1) * sizeof(*d->u.andor.ops));
                break;
        case CMD_LIST:
                d->u.list.cmds = arena_alloc(a, c->u.list.n * sizeof(*d->u.list.cmds));
                for (size_t i = 0; i < c->u.list.n; i++)
                        d->u.list.cmds[i] = copy_command(a, c->u.list.cmds[i]);
                d->u.list.conns = arena_alloc(a, c->u.list.n * sizeof(*d->u.list.conns));
                memcpy(d->u.list.conns, c->u.list.conns,
                       c->u.list.n * sizeof(*d->u.list.conns));
                break;
        case CMD_SUBSHELL:
        case CMD_GROUP:
                d->u.group.sub = copy_command(a, c->u.group.sub);
                break;
        case CMD_IF:
                d->u.if_cmd.cond = copy_command(a, c->u.if_cmd.cond);
                d->u.if_cmd.then_part = copy_command(a, c->u.if_cmd.then_part);
                d->u.if_cmd.else_part = copy_command(a, c->u.if_cmd.else_part);
                break;
        case CMD_WHILE:
        case CMD_UNTIL:
                d->u.loop.cond = copy_command(a, c->u.loop.cond);
                d->u.loop.body = copy_command(a, c->u.loop.body);
                break;
        case CMD_FOR:
        case CMD_SELECT:
                d->u.for_cmd.var = copy_str(a, c->u.for_cmd.var);
                d->u.for_cmd.words = copy_word_list(a, c->u.for_cmd.words);
                d->u.for_cmd.arith_init = copy_str(a, c->u.for_cmd.arith_init);
                d->u.for_cmd.arith_cond = copy_str(a, c->u.for_cmd.arith_cond);
                d->u.for_cmd.arith_step = copy_str(a, c->u.for_cmd.arith_step);
                d->u.for_cmd.body = copy_command(a, c->u.for_cmd.body);
                break;
        case CMD_CASE:
                d->u.case_cmd.word = copy_word(a, c->u.case_cmd.word);
                d->u.case_cmd.clauses = copy_case_clause(a, c->u.case_cmd.clauses);
                break;
        case CMD_FUNCTION:
                d->u.func.name = arena_strdup(a, c->u.func.name);
                d->u.func.body = copy_command(a, c->u.func.body);
                d->u.func.src_text = arena_strdup(a, c->u.func.src_text);
                d->u.func.body_text = arena_strdup(a, c->u.func.body_text);
                break;
        case CMD_ARITH:
                d->u.arith.text = arena_strdup(a, c->u.arith.text);
                break;
        case CMD_COND:
                d->u.cond.text = arena_strdup(a, c->u.cond.text);
                d->u.cond.expr = copy_cond(a, c->u.cond.expr);
                break;
        case CMD_NEGATE:
                d->u.negate.cmd = copy_command(a, c->u.negate.cmd);
                break;
        case CMD_TIME:
                d->u.time_cmd.cmd = copy_command(a, c->u.time_cmd.cmd);
                break;
        case CMD_COPROC:
                d->u.coproc.name = arena_strdup(a, c->u.coproc.name);
                d->u.coproc.body = copy_command(a, c->u.coproc.body);
                break;
        }
        return d;
}

command* nonnull astcopy_command(arena* nonnull a, const command* nonnull c)
{
        command* nonnull d = copy_command(a, c);
        return d;
}
