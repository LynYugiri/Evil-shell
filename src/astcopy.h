// vim: set sw=8 ts=8 et:
#ifndef SH_ASTCOPY_H
#define SH_ASTCOPY_H

#include "ast.h"

/* deep-copy a function AST into A (owned strings included) */
command* nonnull astcopy_command(arena* nonnull a, const command* nonnull c);
redirect* nullable astcopy_redirects(arena* nonnull a, const redirect* nullable r);

#endif
