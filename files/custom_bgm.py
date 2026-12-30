"""Custom BGM for Super3DX+: a window that adds four soundtracks, WMMT4, WMMT5, WMMT6 and CUSTOM, playing your own songs.

Started by "Custom BGM.bat". It changes the sources of your own Super3DX+ folder and rebuilds only the player;
it contains no game files and no music. Parts of the code below are changed lines of Super3DX+ (MIT licence,
(c) 2026 smolderyguest, (c) 2026 Allannn-sudo); see README.txt.
"""
import glob
import importlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import traceback
import unicodedata

import old_versions

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS = os.path.join(HERE, "settings.json")
WIN = os.name == "nt"
EXE = "super3dx.exe" if WIN else "super3dx"
HIDE = {"creationflags": 0x08000000} if WIN else {}  # (no black window for each tool)


# the soundtracks: (name in the game, folder in the built game); the same as MOD_SET in the code below
SETS = (("CUSTOM", "music"), ("WMMT4", "music-wmmt4"), ("WMMT5", "music-wmmt5"), ("WMMT6", "music-wmmt6"))
# their logos: (file here, folder, name there); logo-wide.png is the one beside a song's name, where there is one
LOGOS = (("wmmt4_logo.png", "music-wmmt4", "logo.png"), ("wmmt5_logo.png", "music-wmmt5", "logo.png"), ("wmmt5_logo_wide.png", "music-wmmt5", "logo-wide.png"),
         ("wmmt6_logo.png", "music-wmmt6", "logo.png"), ("wmmt6_logo_wide.png", "music-wmmt6", "logo-wide.png"))


class Stop(Exception):
    """a plain message for the player"""


# (file, original text, new text); each original must be found exactly once
EDITS = [
    ("src/menu.c", '#include <sys/stat.h>\n', '#include <sys/stat.h>\n#include <dirent.h> /* custom bgm */\n'),

    ("src/menu.c",
     'static const struct { int lines; const char *const *file; int logo; } BGM_SETS[3] = {\n',
     '''/* custom bgm: the sources after the arcade's three, each the .ogg files of a folder of the game's, by name. At most 29 songs: a versus sends the
 * line + 2 in 5 bits, the source in the 3 above */
#define CUSTOM_SET 3 /* the first of them */
#define MOD_SETS 4
#define CUSTOM_MAX 29
static const struct { const char *dir, *name; } MOD_SET[MOD_SETS] = { { "mods/music", "CUSTOM" }, { "mods/music-wmmt4", "WMMT4" }, { "mods/music-wmmt5", "WMMT5" }, { "mods/music-wmmt6", "WMMT6" } };
static char CUSTOM_PATH[MOD_SETS][CUSTOM_MAX][96], CUSTOM_TITLE[MOD_SETS][CUSTOM_MAX][64];
static const char *CUSTOM_FILE[MOD_SETS][CUSTOM_MAX + 2]; /* RANDOM first, NO BGM last */
static int custom_n[MOD_SETS];
static char custom_dir[1024]; /* (the data folder) */
static char custom_name[21]; /* the player's own word for CUSTOM (name.txt in its folder) */
/* how many songs a source of the player's has (0: one of the arcade's, or none there) */
static int set_songs(int set) { return set >= CUSTOM_SET && set < CUSTOM_SET + MOD_SETS ? custom_n[set - CUSTOM_SET] : 0; }
/* a song's title: its file name less a leading track number ("01 ", "01_", "01-") */
static const char *custom_title(int set, int line) {
  const char *s = CUSTOM_TITLE[set - CUSTOM_SET][line - 1], *p = s;
  while (*p >= '0' && *p <= '9') ++p;
  if (p == s || (*p != ' ' && *p != '_' && *p != '-')) return s;
  while (*p == ' ' || *p == '_' || *p == '-') ++p;
  return *p ? p : s;
}
static struct { int lines; const char *const *file; int logo; } BGM_SETS[CUSTOM_SET + MOD_SETS] = {
'''),

    ("src/menu.c",
     '{ 14, SONG_FILE_R, JID(0x19ce) }, /* (the Japan build\'s sprite ids: JID maps them) */\n};\n',
     '''{ 14, SONG_FILE_R, JID(0x19ce) }, /* (the Japan build's sprite ids: JID maps them) */
  { 2, CUSTOM_FILE[0], -1 }, { 2, CUSTOM_FILE[1], -1 }, { 2, CUSTOM_FILE[2], -1 }, { 2, CUSTOM_FILE[3], -1 }, /* custom bgm */
};
static int custom_cmp(const void *a, const void *b) { return strcmp(a, b); }
static void custom_scan(const char *data_dir, int s) {
  char dir[1100];
  int n = 0;
  snprintf(dir, sizeof dir, "%s/../%s", data_dir, MOD_SET[s].dir);
  custom_n[s] = 0, BGM_SETS[CUSTOM_SET + s].lines = 2;
  DIR *d = opendir(dir);
  if (!d) return;
  for (struct dirent *e; n < CUSTOM_MAX && (e = readdir(d));) {
    size_t len = strlen(e->d_name);
    if (len < 5 || len - 4 >= sizeof CUSTOM_TITLE[0][0] || e->d_name[0] == '.' || strcmp(e->d_name + len - 4, ".ogg")) continue;
    memcpy(CUSTOM_TITLE[s][n], e->d_name, len - 4);
    CUSTOM_TITLE[s][n++][len - 4] = 0;
  }
  closedir(d);
  qsort(CUSTOM_TITLE[s], (size_t)n, sizeof CUSTOM_TITLE[0][0], custom_cmp);
  CUSTOM_FILE[s][0] = CUSTOM_FILE[s][n + 1] = NULL;
  for (int i = 0; i < n; ++i) { /* (the player opens <data>/sound/bgm/<name>.ogg) */
    snprintf(CUSTOM_PATH[s][i], sizeof CUSTOM_PATH[0][0], "../../../%s/%s", MOD_SET[s].dir, CUSTOM_TITLE[s][i]);
    CUSTOM_FILE[s][i + 1] = CUSTOM_PATH[s][i];
  }
  custom_n[s] = n, BGM_SETS[CUSTOM_SET + s].lines = n + 2;
  fprintf(stderr, "mods: %d %s song(s)\\n", n, MOD_SET[s].name);
}
static void custom_name_read(const char *data_dir) {
  char p[1200], line[128] = "";
  size_t n = 0;
  snprintf(p, sizeof p, "%s/../%s/name.txt", data_dir, MOD_SET[0].dir);
  FILE *f = fopen(p, "rb");
  if (f) {
    if (!fgets(line, sizeof line, f)) line[0] = 0;
    fclose(f);
  }
  for (const char *c = line; *c && n < sizeof custom_name - 1; ++c)
    if (*c > ' ' ? *c < 127 : *c == ' ' && n > 0) custom_name[n++] = *c; /* (what the game's font has) */
  while (n > 0 && custom_name[n - 1] == ' ') --n;
  custom_name[n] = 0;
}
static const char *custom_label(int set) { return set == CUSTOM_SET && custom_name[0] ? custom_name : MOD_SET[set - CUSTOM_SET].name; }
void menu_custom_music(const char *data_dir) {
  snprintf(custom_dir, sizeof custom_dir, "%s", data_dir);
  custom_name_read(data_dir);
  for (int s = 0; s < MOD_SETS; ++s) custom_scan(data_dir, s);
}
/* the picture of a set's line: the player's have only RANDOM's and NO BGM's (Maxi 3's), their songs are written (custom_text) */
static int bgm_name_art(int set, int line) {
  if (set < CUSTOM_SET) return anm_sprite(BGM_TEXT + 30 * set + line);
  return line <= 0 ? anm_sprite(BGM_TEXT) : line > set_songs(set) ? anm_sprite(BGM_TEXT + BGM_LINES - 1) : -1;
}
/* a player's source's logo (its folder's logo.png, or logo-wide.png) with its left edge (ax 0), middle (0.5) or right edge (1) at x and its middle at y,
 * at most w x h, on the 640 x 480 screen; between hud_ui_begin and _end. 0: none */
static int custom_logo(int set, int wide, float x, float y, float ax, float w, float h, float a, int dim) {
  char p[1200];
  snprintf(p, sizeof p, "%s/../%s/%s", custom_dir, MOD_SET[set - CUSTOM_SET].dir, wide ? "logo-wide.png" : "logo.png");
  return hud_ui_logo(2 * (set - CUSTOM_SET) + wide, p, x * 1.6f, y * 1.6f, ax, w * 1.6f, h * 1.6f, a, dim);
}
/* the same where animation anim has the source's logo, sprite: at the right end of the arcade's row of three (MT3's), as MT1 and 2's and R's are */
static void custom_logo_at(int anim, int frame, int sprite, int set, float fade, float screen_w, float screen_h) {
  float xf[6], mul[4], add[4];
  int row = anm_sprite(BGM_SETS[0].logo);
  if (set < CUSTOM_SET || !anm_sprite_xf(anim, frame, anm_sprite(sprite), xf, mul, add)) return;
  float w = anm_sprite_width(row), x = xf[0] + xf[2] * w, y = xf[1] + 0.5f * xf[5] * anm_sprite_height(row);
  fade *= mul[3];
  if (w <= 0 || fade <= 0) return;
  hud_ui_begin(screen_w, screen_h);
  if (!custom_logo(set, 1, x, y, 1, (w < 206.0f ? w : 206.0f) * xf[2], 27.0f * xf[5], fade, 0))
    custom_logo(set, 0, x, y, 1, 76.0f * xf[2], 28.0f * xf[5], fade, 0);
  hud_ui_end();
}
/* a player's song's title where animation anim has the song's name, shrunk to fit */
static void custom_text(int anim, int frame, int set, int line, float fade, float screen_w, float screen_h) {
  float r[4];
  if (line < 1 || line > set_songs(set) || !anm_sprite_rect(anim, frame, anm_sprite(T_BGM_FONT), r)) return;
  const char *s = custom_title(set, line);
  float px = 2.25f, w = hud_ui_text_width(s, px), x = r[0] * 1.6f, room = 1000.0f - x; /* (the size of the arcade's own titles) */
  if (room < 200.0f) room = 200.0f;
  if (w > room) px *= room / w;
  hud_ui_begin(screen_w, screen_h);
  hud_ui_text_song(s, x, 0.8f * (r[1] + r[3]) - 3.2f - 3.5f * px, px, fade);
  hud_ui_end();
}
'''),

    # the story has a song per race for each arcade source: with the player's sources, any of theirs
    ("src/menu.c",
     'static int bgm_set(const menu_state *m);\nvoid menu_story_song(menu_state *m, int race) {\n',
     'static int bgm_set(const menu_state *m);\nstatic int set_songs(int set); /* custom bgm */\nvoid menu_story_song(menu_state *m, int race) {\n'),
    ("src/menu.c",
     '  int line = STORYBGM[m->story_pick][race][bgm_set(m)];\n',
     '  if (bgm_set(m) > 2) { m->song = 1 + rand() % set_songs(bgm_set(m)); return; } /* custom bgm */\n'
     '  int line = STORYBGM[m->story_pick][race][bgm_set(m)];\n'),

    # the time zone and BGM select
    ("src/menu.c",
     '  anm_swap name[2] = { { anm_sprite(T_BGM_FONT), anm_sprite(BGM_TEXT + 30 * set + m->sel) },\n'
     '                       { anm_sprite(JID(0x1643)), anm_sprite(BGM_SETS[set].logo) } };\n',
     '  anm_swap name[2] = { { anm_sprite(T_BGM_FONT), bgm_name_art(set, m->sel) }, /* custom bgm */\n'
     '                       { anm_sprite(JID(0x1643)), set >= CUSTOM_SET ? -1 : anm_sprite(BGM_SETS[set].logo) } };\n'),
    ("src/menu.c",
     '    draw_day_select(m, clock, fade, bars);\n',
     '    draw_day_select(m, clock, fade, bars);\n'
     '    if (bgm_set(m) >= CUSTOM_SET && !ten_pick(m) && (!m->vs.day || m->vs.me == m->vs.picker)) { /* custom bgm */\n'
     '      custom_text(ID.day_sound, 0, bgm_set(m), m->sel, fade, screen_w, screen_h);\n'
     '      custom_logo_at(ID.day_sound, 0, JID(0x1643), bgm_set(m), fade, screen_w, screen_h);\n'
     '    }\n'),

    # the race's title page
    ("src/menu.c",
     '  anm_swap snd[2] = { { anm_sprite(T_BGM_FONT), anm_sprite(BGM_TEXT + 30 * set + line) },\n'
     '                      { anm_sprite(T_PRE_LOGO), m->song > 0 ? anm_sprite(BGM_SETS[set].logo) : -1 } };\n',
     '  anm_swap snd[2] = { { anm_sprite(T_BGM_FONT), bgm_name_art(set, line) }, /* custom bgm */\n'
     '                      { anm_sprite(T_PRE_LOGO), m->song > 0 && set < CUSTOM_SET ? anm_sprite(BGM_SETS[set].logo) : -1 } };\n'),
    ("src/menu.c",
     'static void draw_pre(const menu_state *m, float fade) { draw_pre_as(m, fade, 0); }\n',
     '''static void draw_pre(const menu_state *m, float fade) { draw_pre_as(m, fade, 0); }
/* custom bgm: the title over the page just drawn, sliding in with its band */
static void draw_pre_custom(const menu_state *m, float fade, float screen_w, float screen_h) {
  if (bgm_play_set(m) < CUSTOM_SET || ten_pick(m)) return;
  int last = anm_frames(pre_sound_anim) - 1;
  int f = m->t < last ? m->t : last;
  custom_text(pre_sound_anim, f, bgm_play_set(m), m->song, fade, screen_w, screen_h);
  if (m->song > 0) custom_logo_at(pre_sound_anim, f, T_PRE_LOGO, bgm_play_set(m), fade, screen_w, screen_h);
}
'''),
    ("src/menu.c", '    draw_pre(m, fade);\n',
     '    draw_pre(m, fade);\n    draw_pre_custom(m, fade, screen_w, screen_h); /* custom bgm */\n'),
    ("src/menu.c", '  draw_pre_as(m, fade, 1);\n',
     '  draw_pre_as(m, fade, 1);\n  draw_pre_custom(m, fade, screen_w, screen_h); /* custom bgm */\n'),

    ("src/menu.c", 'static void draw_pre_as(const menu_state *m, float fade, int vs) {\n',
     'static int pre_sound_anim = -1; /* custom bgm: the song band drawn */\nstatic void draw_pre_as(const menu_state *m, float fade, int vs) {\n'),
    ("src/menu.c", '  int sound = story && ID.pre_sound_st >= 0 ? ID.pre_sound_st : ID.pre_sound;\n',
     '  int sound = story && ID.pre_sound_st >= 0 ? ID.pre_sound_st : ID.pre_sound;\n  pre_sound_anim = sound; /* custom bgm */\n'),

    # METER / BGM: the player's sources in the sound row, each there only with songs in its folder
    ("src/menu.c", '#define CS_DX 150.0f\n',
     '#define CS_DX 150.0f\n'
     '/* custom bgm: a row\'s choices in their order (a source of the player\'s only with songs, CUSTOM the last). Three are on view: with more, the\n'
     ' * row slides (cs_first the first on view, cs_at where the slide is) */\n'
     '#define CS_MAX (CUSTOM_SET + MOD_SETS)\n'
     'static const int CS_ORDER[CS_MAX] = { 0, 1, 2, 4, 5, 6, 3 };\n'
     'static int cs_first;\nstatic float cs_at;\n'
     'static int cs_shown(int row, int k) { return k >= 0 && k < CS_MAX && (k < 3 || (row == 1 && set_songs(k) > 0)); }\n'
     '/* the choice at a place of the row (-1 none), how many there are, and a choice\'s place */\n'
     'static int cs_nth(int row, int place) {\n'
     '  for (int i = 0; i < CS_MAX && place >= 0; ++i)\n    if (cs_shown(row, CS_ORDER[i]) && place-- == 0) return CS_ORDER[i];\n'
     '  return -1;\n}\n'
     'static int cs_count(int row) {\n  int n = 0;\n  while (cs_nth(row, n) >= 0) ++n;\n  return n;\n}\n'
     'static int cs_place(int row, int k) {\n  int p = 0;\n  while (p < CS_MAX && cs_nth(row, p) != k) ++p;\n  return p;\n}\n'
     '/* a choice\'s middle, and how much of it shows (1 on view, 0 slid off) */\n'
     'static float cs_x(int row, int k) { return CS_X0 + CS_DX * ((float)cs_place(row, k) - (row ? cs_at : 0.0f)); }\n'
     'static float cs_fade(int row, int k) {\n'
     '  float d = (float)cs_place(row, k) - (row ? cs_at : 0.0f), off = d < 0 ? -d : d > 2 ? d - 2 : 0;\n'
     '  return off < 0.45f ? 1.0f - off / 0.45f : 0.0f;\n}\n'
     '/* keep the chosen source on view, sliding there (now: at once) */\n'
     'static void cs_follow(int k, int now) {\n'
     '  int p = cs_place(1, k), last = cs_count(1) - 3;\n'
     '  if (p < cs_first) cs_first = p;\n  if (p > cs_first + 2) cs_first = p - 2;\n'
     '  if (cs_first > last) cs_first = last;\n  if (cs_first < 0) cs_first = 0;\n'
     '  float d = (float)cs_first - cs_at;\n'
     '  cs_at = now || (d < 0.01f && d > -0.01f) ? (float)cs_first : cs_at + 0.22f * d;\n}\n'),
    ("src/menu.c", '  m->focus = 0; /* the meter row */\n', '  m->focus = 0; /* the meter row */\n  cs_follow(bgm_set(m), 1); /* custom bgm */\n'),
    ("src/menu.c", 'static void cardset_step(menu_state *m, const menu_in *in) {\n',
     'static void cardset_step(menu_state *m, const menu_in *in) {\n  cs_follow(bgm_set(m), 0); /* custom bgm */\n'),
    ("src/menu.c",
     '  return s > 0 && s < 3 && cs_open(m, 1, s) ? s : 0;\n',
     '  return s > 0 && cs_shown(1, s) && cs_open(m, 1, s) ? s : 0; /* custom bgm */\n'),
    ("src/menu.c",
     '  if (in->select >= 0) row = in->select / 3, k = in->select % 3;\n  else if (in->dx) k = *v + in->dx;\n  if (k < 0 || k > 2) return;\n',
     '  if (in->select >= 0) row = in->select / CS_MAX, k = in->select % CS_MAX; /* custom bgm */\n'
     '  else if (in->dx) k = cs_nth(row, cs_place(row, row ? bgm_set(m) : *v) + (in->dx > 0 ? 1 : -1));\n'
     '  if (!cs_shown(row, k)) return;\n'),
    ("src/menu.c",
     '      for (int k = 0; k < 3; ++k) {\n        float cx = CS_X0 + CS_DX * (float)k;\n'
     '        if (x >= cx - CS_DX * 0.5f && x < cx + CS_DX * 0.5f) in->select = row * 3 + k;\n',
     '      int go = !row ? -1 : x < 130.0f && x >= 90.0f ? cs_nth(1, cs_first - 1) : x >= 562.0f && x < 602.0f ? cs_nth(1, cs_first + 3) : -1; /* custom bgm: the arrows */\n'
     '      if (go >= 0) return in->select = row * CS_MAX + go, 1;\n'
     '      for (int k = 0; k < CS_MAX; ++k) {\n        if (!cs_shown(row, k) || cs_fade(row, k) < 0.5f) continue;\n        float cx = cs_x(row, k);\n'
     '        if (x >= cx - CS_DX * 0.5f && x < cx + CS_DX * 0.5f) in->select = row * CS_MAX + k;\n'),
    ("src/menu.c",
     '      float x = CS_X0 + CS_DX * (float)k, a = !cs_open(m, row, k) ? 0.18f : now[row] == k ? 1.0f : 0.4f;\n',
     '      float x = cs_x(row, k), a = (!cs_open(m, row, k) ? 0.18f : now[row] == k ? 1.0f : 0.4f) * cs_fade(row, k); /* custom bgm */\n      if (a <= 0) continue;\n'),
    ("src/menu.c",
     '    for (int k = 0; k < 3; ++k) {\n      float x = CS_X0 + CS_DX * (float)k;\n      if (now[row] == k) {\n',
     '    if (row && cs_first > 0) /* custom bgm: an arrow where more choices are */\n'
     '      hud_ui_tri(108.0f * k16, y * k16, 118.0f * k16, (y - 9.0f) * k16, 118.0f * k16, (y + 9.0f) * k16, 1.0f, 0.42f, 0.05f, 1);\n'
     '    if (row && cs_nth(1, cs_first + 3) >= 0)\n'
     '      hud_ui_tri(584.0f * k16, y * k16, 574.0f * k16, (y - 9.0f) * k16, 574.0f * k16, (y + 9.0f) * k16, 1.0f, 0.42f, 0.05f, 1);\n'
     '    for (int k = 0; k < CS_MAX; ++k) {\n      float x = cs_x(row, k), show = cs_shown(row, k) ? cs_fade(row, k) : 0;\n      if (show <= 0) continue;\n'
     '      if (k >= CUSTOM_SET && !custom_logo(k, 0, x, y, 0.5f, 110.0f, 55.0f, now[row] == k ? show : 0.4f * show, now[row] != k)) {\n'
     '        const char *s = custom_label(k);\n'
     '        float px = 4.0f, tw = hud_ui_text_width(s, px);\n'
     '        if (tw > 176.0f) px *= 176.0f / tw, tw = 176.0f; /* (as wide as a logo at most) */\n'
     '        hud_ui_text(s, x * k16 - 0.5f * tw, y * k16 - 3.5f * px, px, 1, 1, 1, now[row] == k ? show : 0.4f * show);\n'
     '      }\n'
     '      if (now[row] == k) {\n'),
    ("src/menu.c",
     '        hud_ui_rect(x0, y0, w, 3, 1.0f, 0.42f, 0.05f, 0.95f);\n        hud_ui_rect(x0, y0 + h - 3, w, 3, 1.0f, 0.42f, 0.05f, 0.95f);\n',
     '        hud_ui_rect(x0, y0, w, 3, 1.0f, 0.42f, 0.05f, 0.95f * show); /* custom bgm */\n        hud_ui_rect(x0, y0 + h - 3, w, 3, 1.0f, 0.42f, 0.05f, 0.95f * show);\n'),

    # versus: the picker's line of a player's source plays this machine's own song of that number; without one, Maxi 3's
    ("src/menu.c", 'set = pick >> 5 & 3;\n  if (set > 2) set = 0;\n',
     'set = pick >> 5 & 7; /* custom bgm */\n  if (set > 2 && (!set_songs(set) || song > set_songs(set))) set = 0;\n'),

    # white letters with a red edge, as the arcade's song titles: red added to the font's black edge, white stays white
    ("src/hud.h", 'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a);\n',
     'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a);\n'
     'void hud_ui_text_song(const char *s, float x, float y, float px, float a); /* custom bgm */\n'
     '/* custom bgm: the picture in the file path (read once for each slot, 0 .. 15), its empty edges cut, fitted into maxw x maxh, the part ax of its\n * width (0.5: the middle) at x and its middle at cy; dim: in greys.\n'
     ' * 0 if there is none */\n'
     'int hud_ui_logo(int slot, const char *path, float x, float cy, float ax, float maxw, float maxh, float a, int dim);\n'),
    ("src/hud.c", 'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a) {\n',
     '''/* custom bgm: the picture reader, where this version of the game does not have it here already (since 1.3.3 it does, for mods/nameplate) */
#ifndef STBI_INCLUDE_STB_IMAGE_H
#define STB_IMAGE_STATIC
#define STBI_ONLY_PNG
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"
#endif
/* custom bgm: a soundtrack's logo, a PNG of the player's */
int hud_ui_logo(int slot, const char *path, float x, float cy, float ax, float maxw, float maxh, float a, int dim) {
  static struct { int tried; hud_sprite s[2]; } L[16]; /* (as it is, and in greys) */
  if (slot < 0 || slot > 15 || !tex_prog) return 0;
  if (!L[slot].tried) {
    L[slot].tried = 1;
    int w = 0, h = 0, comp = 0, x0, y0 = -1, x1 = -1, y1 = -1;
    unsigned char *px = stbi_load(path, &w, &h, &comp, 4);
    if (px && w <= 4096 && h <= 4096) {
      x0 = w;
      for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x)
          if (px[((size_t)y * w + x) * 4 + 3] > 16) {
            if (y0 < 0) y0 = y;
            y1 = y;
            if (x < x0) x0 = x;
            if (x > x1) x1 = x;
          }
      if (x1 >= x0 && y0 >= 0) {
        const int cw = x1 - x0 + 1, ch = y1 - y0 + 1;
        for (int y = 0; y < ch; ++y) memmove(px + (size_t)y * cw * 4, px + ((size_t)(y + y0) * w + x0) * 4, (size_t)cw * 4);
        for (int g = 0; g < 2; ++g) {
          if (g)
            for (size_t i = 0; i < (size_t)cw * ch; ++i) {
              unsigned char *p = px + i * 4;
              p[0] = p[1] = p[2] = (unsigned char)((p[0] * 77 + p[1] * 150 + p[2] * 29) >> 8);
            }
          L[slot].s[g].tex = upload(px, (unsigned)cw, (unsigned)ch);
          glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR);
          glGenerateMipmap(GL_TEXTURE_2D);
          L[slot].s[g].w = (float)cw, L[slot].s[g].h = (float)ch;
        }
      }
      fprintf(stderr, "mods: logo %s, %dx%d\\n", path, w, h);
    }
    if (px) stbi_image_free(px);
  }
  const hud_sprite *s = &L[slot].s[dim != 0];
  if (!s->tex) return 0;
  ui_flush();
  glUseProgram(tex_prog);
  glUniformMatrix4fv(u_tproj, 1, GL_FALSE, ui_proj.m);
  glUniform1i(u_tex, 0);
  glActiveTexture(GL_TEXTURE0);
  glEnableVertexAttribArray(1);
  tint(1, 1, 1, a);
  tint_add(0, 0, 0);
  float k = maxw / s->w < maxh / s->h ? maxw / s->w : maxh / s->h;
  draw_k(s, x + (0.5f - ax) * s->w * k, cy, 0, k);
  tint(1, 1, 1, 1);
  glDisableVertexAttribArray(1);
  glUseProgram(prog);
  glEnableVertexAttribArray(0);
  return 1;
}
/* custom bgm: a song's title, white with a red edge and no shadow */
void hud_ui_text_song(const char *s, float x, float y, float px, float a) {
  if (!font_ok()) {
    hud_ui_text(s, x, y, px, 1, 0.1f, 0.1f, a);
    return;
  }
  ui_flush();
  float k = font_k(px), adv = FONT_ADV * k, half = FONT_CELL * k * 0.5f, cx = x + half;
  glUseProgram(tex_prog);
  glUniformMatrix4fv(u_tproj, 1, GL_FALSE, ui_proj.m);
  glUniform1i(u_tex, 0);
  glActiveTexture(GL_TEXTURE0);
  glEnableVertexAttribArray(1);
  tint(1, 1, 1, a);
  tint_add(1, 0, 0);
  for (const char *c = s; *c; ++c, cx += adv) {
    int ch = (unsigned char)*c;
    if (ch < 0x20 || ch > 0x7E) ch = '?';
    if (ch != ' ') sprite_k(SPR_FONT + ch - 0x20, cx, y - FONT_CAP_TOP * k + half, 0, k);
  }
  tint_add(0, 0, 0);
  tint(1, 1, 1, 1);
  glDisableVertexAttribArray(1);
  glUseProgram(prog);
  glEnableVertexAttribArray(0);
}
float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a) {
'''),

    ("src/menu.h", 'int menu_bgm_set(const menu_state *m);\n',
     'int menu_bgm_set(const menu_state *m);\n/* custom bgm: finds the songs of the game folder\'s mods/music, mods/music-wmmt4, mods/music-wmmt5 and mods/music-wmmt6, once at the start; how many the car\'s source has */\n'
     'void menu_custom_music(const char *data_dir);\nint menu_custom_count(const menu_state *m);\n'),
    ("src/menu.c", 'int menu_bgm_set(const menu_state *m) { return bgm_set(m); }\n',
     'int menu_bgm_set(const menu_state *m) { return bgm_set(m); }\nint menu_custom_count(const menu_state *m) { return set_songs(bgm_set(m)); } /* custom bgm */\n'),

    ("src/app.c", '  menu_init(&G.menu);\n', '  menu_init(&G.menu);\n  menu_custom_music(G.data_dir); /* custom bgm */\n'),
    # the 32-man level changes song by the rivals beaten
    ("src/app.c",
     '  const signed char *l = TEN_EXT_LINE[s][menu_bgm_set(&G.menu)];\n',
     '  if (menu_bgm_set(&G.menu) > 2) { /* custom bgm */\n'
     '    if (s != stage) stage = s, pick = rand() % menu_custom_count(&G.menu);\n'
     '    return menu_bgm_line(&G.menu, 1 + pick % menu_custom_count(&G.menu));\n'
     '  }\n'
     '  const signed char *l = TEN_EXT_LINE[s][menu_bgm_set(&G.menu)];\n'),
    # the save: the player's sources (1 CUSTOM, 2 WMMT4, 3 WMMT5, 4 WMMT6) on a line of its own, so a build without this mod still reads the car's meter
    ("src/app.c",
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl], label);\n',
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl] > 2 ? 0 : G.menu.sound_car[mk][sl], label);\n'
     '    if (G.menu.sound_car[mk][sl] > 2) fprintf(f, "ccustombgm %d %s\\n", G.menu.sound_car[mk][sl] - 2, label); /* custom bgm */\n'),
    ("src/app.c",
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n',
     '    if (sscanf(line, "ccustombgm %d %199[^\\n]", &a, label) == 2) { /* custom bgm */\n'
     '      if (garage_unknown(line, label)) continue;\n'
     '      int mk, c, sl;\n'
     '      if (car_by_label(label, &mk, &c, &sl) && a >= 1 && a <= 4) G.menu.sound_car[mk][sl] = (signed char)(2 + a);\n'
     '      continue;\n'
     '    }\n'
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n'),
]


KINDS = (".mp3", ".flac", ".wav", ".m4a", ".aac", ".ogg", ".opus", ".wma")
LOUDNESS = -12  # LUFS: closer to 0 is louder, if yours sound quieter or louder than the game's own songs
MAX = (28, 28, 28, 29)  # songs in each of SETS (29 is the most the game can hold)
BLEND = 2  # seconds, for --smooth
_CUT = "silenceremove=start_periods=1:start_threshold=-50dB"
TRIM = _CUT + ",areverse," + _CUT + ",areverse"


def title(path):
    s = unicodedata.normalize("NFKD", os.path.splitext(os.path.basename(path))[0])
    s = re.sub(r"^\s*(\d+)\.\s+", r"\1 ", s)  # ("01. Song": the game hides a number only before a space, _ or -)
    s = re.sub(r"[^A-Za-z0-9 _.,!&'()+-]", "", s.encode("ascii", "ignore").decode())
    return re.sub(r"\s+", " ", s).strip(" .")[:60].strip(" .")


def convert(ff, src, dst, smooth):
    """src as a trimmed, evened out .ogg; with smooth its end blended into its start. True if it worked"""
    enc = ["-map_metadata", "-1", "-ar", "44100", "-ac", "2"]
    ogg = ["-c:a", "libvorbis", "-q:a", "6", dst]
    even = "loudnorm=I=%d:TP=-1,aresample=44100,%s" % (LOUDNESS, TRIM)
    tmp = dst + ".tmp.wav"
    try:
        r = subprocess.run([ff, "-y", "-v", "error", "-i", src, "-map", "0:a:0", "-af", even] + enc + ([tmp] if smooth else ogg))
        if smooth and r.returncode == 0:
            blend = "[0:a][1:a]acrossfade=d=%d:c1=qsin:c2=qsin[out]" % BLEND
            r = subprocess.run([ff, "-y", "-v", "error", "-ss", str(BLEND), "-i", tmp, "-t", str(BLEND), "-i", tmp,
                                "-filter_complex", blend, "-map", "[out]"] + enc + ogg)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    if r.returncode == 0 and os.path.isfile(dst) and os.path.getsize(dst) > 10000:
        return True
    if os.path.exists(dst):
        os.remove(dst)
    return False


# ---- the folders ----
def is_source(p):
    return bool(p) and all(os.path.isfile(os.path.join(p, *f.split("/"))) for f in ("build.py", "src/menu.c", "src/app.c"))


def is_built(p):
    """a source folder that has built a game: it has the sources setup.bat makes from the player's own copy"""
    return is_source(p) and all(os.path.isfile(os.path.join(p, *f.split("/"))) for f in ("src/phys/phys_rc.c", "src/cardb.h"))


def is_game(p):
    return bool(p) and os.path.isfile(os.path.join(p, EXE)) and os.path.isdir(os.path.join(p, "data", "sound", "bgm"))


def load():
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save(d):
    try:
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    except OSError:
        pass


def guess(d):
    """fill in the folders that can be found without asking"""
    up = os.path.dirname(HERE)
    home = os.path.expanduser("~")
    if not is_built(d.get("source")):
        near = [d.get("source"), os.path.dirname(d.get("game") or ""), up, os.path.dirname(up)] + glob.glob(os.path.join(os.path.dirname(up), "*"))
        for base in (home, os.path.join(home, "Downloads"), os.path.join(home, "Documents"), os.path.join(home, "Desktop")):
            near += glob.glob(os.path.join(base, "*3DX*")) + glob.glob(os.path.join(base, "*3DX*", "*3DX*"))
        d["source"] = next((p for ok in (is_built, is_source) for p in near if ok(p)), "")  # (one that built a game first: there can be a second, unused copy)
    if not is_game(d.get("game")) and d["source"]:
        s = d["source"]
        near = glob.glob(os.path.join(s, "*")) + glob.glob(os.path.join(os.path.dirname(s), "*"))
        found = [p for p in near if is_game(p) and os.path.isfile(os.path.join(p, "build-info.json"))]
        d["game"] = found[0] if len(found) == 1 else ""  # (several: the player chooses)
    return d


# ---- the mod ----
def read_sources(root):
    raw = {}
    for rel in sorted({e[0] for e in EDITS}):
        with open(os.path.join(root, *rel.split("/")), "rb") as f:
            raw[rel] = f.read()
    return raw


def patched(raw, undo):
    """the sources with the mod put in or taken out, or None if there is nothing to change"""
    crlf = {r: b"\r\n" in b for r, b in raw.items()}
    text = {r: b.decode("utf-8").replace("\r\n", "\n") for r, b in raw.items()}
    installed = "void menu_custom_music(" in text["src/menu.c"]
    current = '"WMMT6"' in text["src/menu.c"]
    if installed != undo and (current or undo):
        return None

    def swap(edits, back=False):
        for rel, old, new in (reversed(edits) if back else edits):
            a, b = (new, old) if back else (old, new)
            if text[rel].count(a) != 1:
                raise Stop("This version of Super3DX+ is too different for this version of the mod, so nothing was changed.\n"
                           "Look for a newer version of the mod. (%s: %s)" % (rel, a.strip().split("\n")[0][:90]))
            text[rel] = text[rel].replace(a, b)

    if installed and current:
        swap(EDITS, back=True)
    elif installed:  # an earlier version of the mod comes out first
        past = (old_versions.EDITS_V5 if '"WMMT5"' in text["src/menu.c"] else
                old_versions.EDITS_V4 if "static int cs_first;" in text["src/menu.c"] else
                old_versions.EDITS_V3 if "#define MOD_SETS " in text["src/menu.c"] else old_versions.EDITS_V2)
        if old_versions.V1_TITLE in text["src/menu.c"]:  # (the very first one, with the big white titles)
            text["src/menu.c"] = text["src/menu.c"].replace(old_versions.V1_TITLE, old_versions.V2_TITLE)
            past = [e for e in past if not e[0].startswith("src/hud.")]
        swap(past, back=True)
    if not undo:
        swap(EDITS)
    return {r: (s.replace("\n", "\r\n") if crlf[r] else s).encode("utf-8") for r, s in text.items()}


def write_sources(root, raw):
    for rel, b in raw.items():
        with open(os.path.join(root, *rel.split("/")), "wb") as f:
            f.write(b)


def project(root):
    """the project's own build.py, for what it knows of the game's build and of ffmpeg"""
    if root not in sys.path:
        sys.path.insert(0, root)
    return importlib.import_module("build")


SETUP_FIRST = "Run setup.bat in your Super3DX+ folder once and let it finish, then try again here.\n"


def ready(root, game):
    """stops with the reason if this game cannot be rebuilt from this source folder"""
    b = project(root)
    if not all(os.path.isfile(os.path.join(root, f)) for f in b.GENERATED):
        raise Stop("This Super3DX+ folder has not built a game yet:\n   %s\n"
                   "If you have another Super3DX+ folder, the one your game was built from, click Choose at the top and pick that one.\n"
                   "If this is your only one: run its setup.bat once and let it finish, then try again." % root)
    if b.steps_to_redo(b.read_info(game)) != []:
        raise Stop(SETUP_FIRST + "(Your game was built by a different version of Super3DX+ than the one in that folder.)")
    try:
        with open(os.path.join(game, EXE), "r+b"):
            pass
    except OSError:
        raise Stop("The game is in use. Close it completely, then try again.")


def change(root, game, undo, log):
    ready(root, game)
    before = read_sources(root)
    after = patched(before, undo)
    if after is None and undo:
        log("The mod isn't in the source code. Rebuilding the normal game anyway, to be sure.")
    elif after is None:
        log("The mod is already in the source code. Rebuilding the game with it.")
    try:
        if after:
            write_sources(root, after)
        log("Building the game. This can take a few minutes...")
        env = dict(os.environ, PYTHONUTF8="1", PYTHONUNBUFFERED="1")
        p = subprocess.Popen([sys.executable, "build.py", "exe"], cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", **HIDE)
        for line in p.stdout:
            log("   " + line.rstrip())
        built = os.path.join(root, "build", "windows" if WIN else "macos" if sys.platform == "darwin" else "linux", EXE)
        if p.wait() or not os.path.isfile(built):
            raise Stop("The game could not be built. Your source code was put back as it was, and your game was not touched.\n"
                       "The lines above say why.")
        new = os.path.join(game, EXE + ".new")
        shutil.copy2(built, new)
        os.replace(new, os.path.join(game, EXE))
    except BaseException as e:
        write_sources(root, before)
        if isinstance(e, PermissionError):
            raise Stop("A file is in use or protected. Close the game and try again. Everything was put back as it was.")
        raise
    if undo:
        log("DONE. The mod is out. Your songs are still in the game's mods folder.")
    else:
        for _, folder in SETS:
            os.makedirs(os.path.join(game, "mods", folder), exist_ok=True)
        for pic, folder, name in LOGOS:
            logo = os.path.join(game, "mods", folder, name)
            if not os.path.exists(logo):  # (one of the player's own stays)
                shutil.copyfile(os.path.join(HERE, pic), logo)
        log("DONE. The mod is in. Next: add your songs with buttons 2 to 5. Songs you added before are still there.")


def add_songs(root, game, which, songs, smooth, log):
    ff = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or project(root).find_ffmpeg()
    if not ff:
        raise Stop("ffmpeg was not found. " + SETUP_FIRST)
    out = os.path.join(game, "mods", SETS[which][1])
    os.makedirs(out, exist_ok=True)
    good, used = 0, set()
    for i, src in enumerate(songs, 1):
        name = base = title(src) or "Song %02d" % i
        k = 2
        while name.lower() in used:  # (two of these files with the same name)
            name, k = "%s %d" % (base[:56], k), k + 1
        used.add(name.lower())
        dst = os.path.join(out, name + ".ogg")
        if os.path.abspath(src) == os.path.abspath(dst):
            log("Already there: " + name)
            continue
        if not os.path.exists(dst) and sum(f.endswith(".ogg") for f in os.listdir(out)) >= MAX[which]:
            log("Skipped, %s is full (%d songs): %s" % (SETS[which][0], MAX[which], name))
            continue
        log("Converting: " + name)
        ok = convert(ff, src, dst, smooth)
        good += ok
        if not ok:
            log("   FAILED: that file could not be read as music")
    n = sum(f.endswith(".ogg") for f in os.listdir(out))
    log("DONE. Added %d. %s has %d of %d songs. Restart the game to see them." % (good, SETS[which][0], n, MAX[which]))


NAME_MAX = 20  # letters the game reads from name.txt


def put_away(out):
    """CUSTOM's picture, if it has one, kept under another name"""
    for name in ("logo.png", "logo-wide.png"):
        if os.path.exists(os.path.join(out, name)):
            os.replace(os.path.join(out, name), os.path.join(out, "old-" + name))


def custom_picture(root, game, src, log):
    """a picture of the player's as CUSTOM's logo"""
    ff = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or project(root).find_ffmpeg()
    if not ff:
        raise Stop("ffmpeg was not found. " + SETUP_FIRST)
    out = os.path.join(game, "mods", SETS[0][1])
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "new-logo.png")
    fit = "scale=w='min(1000,iw)':h='min(500,ih)':force_original_aspect_ratio=decrease,format=rgba"
    try:
        with open(src, "rb") as pic:  # (sent in: ffmpeg would read a % in a picture's name as a number)
            r = subprocess.run([ff, "-y", "-v", "error", "-i", "pipe:0", "-frames:v", "1", "-vf", fit, "-update", "1", tmp], stdin=pic, **HIDE)
        if r.returncode or not os.path.isfile(tmp) or not os.path.getsize(tmp):
            raise Stop("That file could not be read as a picture. Your logo was not changed. Try a PNG or JPG.")
        put_away(out)
        os.replace(tmp, os.path.join(out, "logo.png"))
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    log("DONE. CUSTOM now shows your picture. Restart the game to see it.")


def custom_word(game, word, log):
    """a word of the player's in place of CUSTOM; an empty one brings CUSTOM back"""
    word = re.sub(r"\s+", " ", word).strip()
    if re.search(r"[^ -~]", word) or len(word) > NAME_MAX:
        raise Stop("Use up to %d English letters, numbers and signs. Nothing was changed." % NAME_MAX)
    out = os.path.join(game, "mods", SETS[0][1])
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "name.txt")
    if word:
        with open(path, "w", encoding="ascii") as f:
            f.write(word + "\n")
    elif os.path.exists(path):
        os.remove(path)
    put_away(out)
    log("DONE. The game now shows the text: %s. Restart the game to see it." % (word or SETS[0][0]))


# ---- the window ----
def window():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    d = guess(load())
    save(d)
    q = queue.Queue()
    w = tk.Tk()
    w.title("Custom BGM for Super3DX+")
    w.minsize(640, 520)
    f = ttk.Frame(w, padding=14)
    f.pack(fill="both", expand=True)
    f.columnconfigure(1, weight=1)
    smooth = tk.BooleanVar(value=False)
    shown = {"source": tk.StringVar(), "game": tk.StringVar()}
    label = {"source": "Super3DX+ folder (has setup.bat)", "game": "Your built game (has %s)" % EXE}
    test = {"source": is_source, "game": is_game}

    def refresh():
        for k in shown:
            shown[k].set(d.get(k) or "Not found yet: click Choose")

    def choose(k):
        p = filedialog.askdirectory(title=label[k], initialdir=d.get(k) or os.path.expanduser("~"))
        if not p:
            return False
        p = os.path.normpath(p)
        if not test[k](p):
            messagebox.showerror("Wrong folder", "That isn't the right folder.\n\n" + label[k])
            return False
        d[k] = p
        guess(d)
        save(d)
        refresh()
        return True

    def have():
        return all(test[k](d.get(k)) or choose(k) for k in ("source", "game"))

    def log(s):
        q.put(s)

    def start(job, *args):
        for b in buttons:
            b.state(["disabled"])
        bar.start(12)

        def work():
            try:
                job(*args, log)
            except Stop as e:
                log("STOPPED. %s" % e)
            except SystemExit as e:
                log("STOPPED. %s" % e.code)
            except Exception:
                log("STOPPED by an unexpected error:\n" + traceback.format_exc())
            q.put(None)
        threading.Thread(target=work, daemon=True).start()

    def install():
        if have():
            start(change, d["source"], d["game"], False)

    def songs(which):
        if not have():
            return
        s = filedialog.askopenfilenames(title="Choose the songs for %s (hold Ctrl to pick several)" % SETS[which][0],
                                        filetypes=[("Music", " ".join("*" + k for k in KINDS)), ("All files", "*.*")])
        if s:
            start(add_songs, d["source"], d["game"], which, list(s), smooth.get())

    def folder(which):
        if not have():
            return
        p = os.path.join(d["game"], "mods", SETS[which][1])
        os.makedirs(p, exist_ok=True)
        if WIN:
            os.startfile(p)
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", p])

    def look():
        if not have():
            return
        t = tk.Toplevel(w)
        t.title("Change CUSTOM logo")
        t.transient(w)
        t.resizable(False, False)
        p = ttk.Frame(t, padding=14)
        p.pack(fill="both", expand=True)
        word = tk.StringVar()
        try:
            with open(os.path.join(d["game"], "mods", SETS[0][1], "name.txt"), encoding="ascii", errors="ignore") as n:
                word.set(n.readline().strip())
        except OSError:
            pass

        def picture():
            s = filedialog.askopenfilename(parent=t, title="Choose a picture for CUSTOM",
                                           filetypes=[("Pictures", "*.png *.jpg *.jpeg *.webp *.bmp"), ("All files", "*.*")])
            if s:
                t.destroy()
                start(custom_picture, d["source"], d["game"], s)

        def use(s, plain=False):
            if not s.strip() and not plain:
                messagebox.showinfo("No text yet", "Type the text first.", parent=t)
            elif len(s.strip()) > NAME_MAX or re.search(r"[^ -~]", s.strip()):
                messagebox.showinfo("Text can't be used", "Use up to %d English letters, numbers and signs." % NAME_MAX, parent=t)
            else:
                t.destroy()
                start(custom_word, d["game"], s)

        ttk.Label(p, text="A picture. A wide PNG with a see-through background looks best.").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Button(p, text="Choose a picture", command=picture).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 14), ipady=5)
        ttk.Label(p, text="Or your own text, up to %d letters. Short text shows bigger." % NAME_MAX).grid(row=2, column=0, columnspan=2, sticky="w")
        ttk.Entry(p, textvariable=word, width=34).grid(row=3, column=0, sticky="ew", pady=(4, 14))
        ttk.Button(p, text="Use this text", command=lambda: use(word.get())).grid(row=3, column=1, padx=(8, 0), pady=(4, 14))
        ttk.Button(p, text="Go back to the word CUSTOM", command=lambda: use("", True)).grid(row=4, column=0, columnspan=2, sticky="ew", ipady=5)
        t.grab_set()
        return t

    def remove():
        if have() and messagebox.askyesno("Remove the mod", "Take the mod out and rebuild the normal game?\n\nYour songs and saves are kept."):
            start(change, d["source"], d["game"], True)

    for r, k in enumerate(("source", "game")):
        ttk.Label(f, text=label[k]).grid(row=r, column=0, sticky="w", pady=3)
        ttk.Entry(f, textvariable=shown[k], state="readonly").grid(row=r, column=1, sticky="ew", padx=8)
        b = ttk.Button(f, text="Choose", command=lambda k=k: choose(k))
        b.grid(row=r, column=2)
        shown[k].button = b
    g = ttk.Frame(f)
    g.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(12, 4))
    buttons = [shown[k].button for k in shown]
    rows = ((("1. Install the mod", install), ("Remove the mod", remove)),
            (("2. Add CUSTOM songs", lambda: songs(0)), ("Open CUSTOM folder", lambda: folder(0))),
            (("3. Add WMMT4 songs", lambda: songs(1)), ("Open WMMT4 folder", lambda: folder(1))),
            (("4. Add WMMT5 songs", lambda: songs(2)), ("Open WMMT5 folder", lambda: folder(2))),
            (("5. Add WMMT6 songs", lambda: songs(3)), ("Open WMMT6 folder", lambda: folder(3))),
            (("Change CUSTOM logo", look),))
    for r, row in enumerate(rows):
        for c, (t, cmd) in enumerate(row):
            g.columnconfigure(c, weight=1, uniform="b")
            b = ttk.Button(g, text=t, command=cmd)
            b.grid(row=r, column=c, columnspan=3 - len(row), sticky="ew", padx=3, pady=2, ipady=5)
            buttons.append(b)
    ttk.Checkbutton(f, text="Smooth loop: blend each song's end into its start (skips its first 2 seconds)", variable=smooth).grid(row=3, column=0, columnspan=3, sticky="w", pady=4)
    bar = ttk.Progressbar(f, mode="indeterminate")
    bar.grid(row=4, column=0, columnspan=3, sticky="ew", pady=4)
    box = tk.Text(f, height=14, wrap="word", state="disabled")
    box.grid(row=5, column=0, columnspan=3, sticky="nsew", pady=(4, 0))
    f.rowconfigure(5, weight=1)

    def poll():
        try:
            while True:
                s = q.get_nowait()
                if s is None:
                    bar.stop()
                    for b in buttons:
                        b.state(["!disabled"])
                    continue
                box.configure(state="normal")
                box.insert("end", s + "\n")
                box.see("end")
                box.configure(state="disabled")
        except queue.Empty:
            pass
        w.after(100, poll)

    refresh()
    log("Close the game, then click \"1. Install the mod\".")
    poll()
    return w


if __name__ == "__main__":
    try:
        window().mainloop()
    except ImportError:
        sys.exit("This Python has no window support (tkinter). Install Python from https://www.python.org/downloads/ and try again.")
