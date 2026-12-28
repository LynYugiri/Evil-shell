// vim: set sw=8 ts=8 et:
#ifndef SH_ASTCOPY_H
#define SH_ASTCOPY_H

#include "ast.h"

/* deep-copy a function AST (owned heap allocations) */
command* nonnull astcopy_command(const command* nonnull c);
redirect* nullable astcopy_redirects(const redirect* nullable r);
void astfree_command(command* nullable c);
void astfree_redirects(redirect* nullable r);

#endif
