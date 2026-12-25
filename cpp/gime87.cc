#define cxxrtl_design_create cxxrtl_design_create_87      // so that both models fit into one program
#include "model87/top.cc"
#include "model.h"
Gime *make_gime87(const uint8_t *font) { return new GimeModel<cxxrtl_design::p_gime87__chip>(font); }
