// vim: set sw=8 ts=8 et:
#include "evil_readline.h"

#if defined(HAVE_READLINE)
#include <readline/history.h>
#include <readline/readline.h>

static int evil_magic_space(int count, int key)
{
        (void)key;
        return rl_insert(count, ' ');
}

static char* nullable reedit_text;
static rl_hook_func_t* nullable old_startup_hook;

static int reedit_startup_hook(void)
{
        if (reedit_text) {
                rl_insert_text(reedit_text);
                free(reedit_text);
                reedit_text = NULL;
                rl_startup_hook = old_startup_hook;
        }
        return 0;
}
#endif


static int initialized;

static int editing_mode_vi;


void evil_readline_reedit(const char* nonnull line)
{
#if defined(HAVE_READLINE)
        free(reedit_text);
        reedit_text = xstrdup(line);
        old_startup_hook = rl_startup_hook;
        rl_startup_hook = reedit_startup_hook;
#else
        (void)line;
#endif
}


int evil_readline_is_enabled(void)
{
#if defined(HAVE_READLINE)
        return 1;
#else
        return 0;
#endif
}


void evil_readline_set_editing_mode(int vi)
{
        editing_mode_vi = vi;
#if defined(HAVE_READLINE)
        if (!initialized)
                return;
        if (vi)
                rl_vi_editing_mode(1, 0);
        else
                rl_emacs_editing_mode(1, 0);
#else
        (void)vi;
#endif
}


void evil_readline_init(void)
{
        if (initialized)
                return;
        initialized = 1;
#if defined(HAVE_READLINE)
        using_history();
        const char* nullable term = getenv("TERM");
        if (term)
                rl_terminal_name = term;
        rl_instream = stdin;
        rl_outstream = stderr;
        rl_readline_name = "Bash";
        rl_add_defun("magic-space", evil_magic_space, ' ');
        rl_initialize();
        evil_completion_init();
        if (editing_mode_vi)
                rl_vi_editing_mode(1, 0);
#endif
}


char* nullable evil_readline_read(const char* nonnull prompt)
{
        evil_readline_init();
#if defined(HAVE_READLINE)
        return readline(prompt);
#else
        fputs(prompt, stderr);
        fflush(stderr);
        char* nullable line = NULL;
        size_t cap = 0;
        ssize_t n = getline(&line, &cap, stdin);
        if (n < 0) {
                free(line);
                return NULL;
        }
        if (n > 0 && line[n - 1] == '\n')
                line[n - 1] = '\0';
        return line;
#endif
}


void evil_readline_add_history(const char* nonnull line)
{
#if defined(HAVE_READLINE)
        add_history(line);
#else
        (void)line;
#endif
}


int evil_readline_history_number(void)
{
#if defined(HAVE_READLINE)
        using_history();
        return history_base + history_length;
#else
        return 1;
#endif
}

