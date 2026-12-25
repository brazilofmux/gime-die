#include "gime.h"
Gime *make_gime86(const uint8_t *font); Gime *make_gime87(const uint8_t *font);
std::unique_ptr<Gime> Gime::make(int year, const uint8_t font[1024]) { return std::unique_ptr<Gime>(year == 1987 || year == 87 ? make_gime87(font) : make_gime86(font)); }
static const GimeGap table[] = {
#include "gaps.inc"
};
const GimeGap *Gime::gaps(int &count) { count = sizeof table / sizeof *table; return table; }
