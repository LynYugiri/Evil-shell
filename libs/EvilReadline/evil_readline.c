// vim: set sw=8 ts=8 et:
#include "evil_readline.h"

#if defined(HAVE_READLINE)
#include <readline/history.h>
#include <readline/readline.h>
#endif

static int initialized;

void evil_readline_init(void)
{
        if (initialized)
                return;
        initialized = 1;
#if defined(HAVE_READLINE)
        using_history();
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
