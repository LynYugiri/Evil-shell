// vim: set sw=8 ts=8 et:
#include "evil_readline.h"

#include "exec.h"
#include "expand.h"
#include "shell.h"
#include "var.h"

int evil_prompt_run_command(shell* nonnull sh)
{
        var* nullable v = var_find(sh->scope, "PROMPT_COMMAND");
        if (!v)
                return 0;
        int save = sh->lc.status;
        strvec cmds;
        sv_init(&cmds);
        if (v->attrs & V_ASSOC) {
                /* bash does not execute associative arrays here */
        } else if (v->attrs & V_ARRAY) {
                var_array_iter it;
                var_array_iter_init(&it, v);
                intmax_t idx;
                char* nullable val = NULL;
                while (var_array_iter_next(&it, &idx, &val))
                        if (val && *val)
                                sv_push(&cmds, xstrdup(val));
        } else if (v->value && *v->value) {
                sv_push(&cmds, xstrdup(v->value));
        }
        int status = 0;
        for (size_t k = 0; k < cmds.len; k++) {
                status = sh_run_top(sh, cmds.v[k], 1);
                if (sh->xs.exn_kind == EXN_EXIT || sh->xs.exn_kind == EXN_FATAL)
                        break;
        }
        sv_free(&cmds);
        if (sh->xs.exn_kind != EXN_EXIT && sh->xs.exn_kind != EXN_FATAL)
                sh->lc.status = save;
        return status;
}


void evil_prompt_print_ps0(shell* nonnull sh)
{
        const char* nullable raw = var_get_str(sh->scope, "PS0");
        if (!raw || !*raw)
                return;
        char* nonnull out = sh_prompt_expand_ex(sh, raw, evil_readline_is_enabled());
        fputs(out, stderr);
        fflush(stderr);
        free(out);
}

