#include "model86/top.cc"
#include "model.h"
Gime *make_gime86(const uint8_t *font) { return new GimeModel<cxxrtl_design::p_gime86__chip>(font); }
