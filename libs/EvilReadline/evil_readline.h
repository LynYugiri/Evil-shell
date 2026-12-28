// vim: set sw=8 ts=8 et:
#ifndef EVIL_READLINE_H
#define EVIL_READLINE_H

#include "common.h"

/* Initialize the line-editing layer. Idempotent. */
void evil_readline_init(void);

/* Read one line using PROMPT. Returns a malloc'd line without its trailing
 * newline, or NULL on EOF/error. The caller owns the returned string. */
char* nullable evil_readline_read(const char* nonnull prompt);

/* Add one line to the in-memory history list. */
void evil_readline_add_history(const char* nonnull line);

#endif
