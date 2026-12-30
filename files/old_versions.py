"""The code changes of the mod's earlier versions (V1 and V2: CUSTOM only; V3: CUSTOM and WMMT4 in a row of five; V4: the row slides, with logos; V5: WMMT5), to take them out of a copy that has them."""

# (file, original text, new text); each original must be found exactly once
EDITS_V2 = [
    ("src/menu.c", '#include <sys/stat.h>\n', '#include <sys/stat.h>\n#include <dirent.h> /* custom bgm */\n'),

    ("src/menu.c",
     'static const struct { int lines; const char *const *file; int logo; } BGM_SETS[3] = {\n',
     '''/* custom bgm: the fourth source, the .ogg files of the game folder's mods/music by name. At most 28: a versus sends the line + 2 in 5 bits */
#define CUSTOM_SET 3
#define CUSTOM_MAX 28
static char CUSTOM_PATH[CUSTOM_MAX][96], CUSTOM_TITLE[CUSTOM_MAX][64];
static const char *CUSTOM_FILE[CUSTOM_MAX + 2]; /* RANDOM first, NO BGM last */
static int custom_n;
/* a song's title: its file name less a leading track number ("01 ", "01_", "01-") */
static const char *custom_title(int line) {
  const char *s = CUSTOM_TITLE[line - 1], *p = s;
  while (*p >= '0' && *p <= '9') ++p;
  if (p == s || (*p != ' ' && *p != '_' && *p != '-')) return s;
  while (*p == ' ' || *p == '_' || *p == '-') ++p;
  return *p ? p : s;
}
static struct { int lines; const char *const *file; int logo; } BGM_SETS[4] = {
'''),

    ("src/menu.c",
     '{ 14, SONG_FILE_R, JID(0x19ce) }, /* (the Japan build\'s sprite ids: JID maps them) */\n};\n',
     '''{ 14, SONG_FILE_R, JID(0x19ce) }, /* (the Japan build's sprite ids: JID maps them) */
  { 2, CUSTOM_FILE, -1 }, /* custom bgm */
};
static int custom_cmp(const void *a, const void *b) { return strcmp(a, b); }
void menu_custom_music(const char *data_dir) {
  char dir[1100];
  snprintf(dir, sizeof dir, "%s/../mods/music", data_dir);
  custom_n = 0, BGM_SETS[CUSTOM_SET].lines = 2;
  DIR *d = opendir(dir);
  if (!d) return;
  for (struct dirent *e; custom_n < CUSTOM_MAX && (e = readdir(d));) {
    size_t n = strlen(e->d_name);
    if (n < 5 || n - 4 >= sizeof CUSTOM_TITLE[0] || e->d_name[0] == '.' || strcmp(e->d_name + n - 4, ".ogg")) continue;
    memcpy(CUSTOM_TITLE[custom_n], e->d_name, n - 4);
    CUSTOM_TITLE[custom_n++][n - 4] = 0;
  }
  closedir(d);
  qsort(CUSTOM_TITLE, (size_t)custom_n, sizeof CUSTOM_TITLE[0], custom_cmp);
  CUSTOM_FILE[0] = CUSTOM_FILE[custom_n + 1] = NULL;
  for (int i = 0; i < custom_n; ++i) { /* (the player opens <data>/sound/bgm/<name>.ogg) */
    snprintf(CUSTOM_PATH[i], sizeof CUSTOM_PATH[i], "../../../mods/music/%s", CUSTOM_TITLE[i]);
    CUSTOM_FILE[i + 1] = CUSTOM_PATH[i];
  }
  BGM_SETS[CUSTOM_SET].lines = custom_n + 2;
  fprintf(stderr, "mods: %d custom song(s)\\n", custom_n);
}
/* the picture of a set's line: CUSTOM has only RANDOM's and NO BGM's (Maxi 3's), its songs are written (custom_text) */
static int bgm_name_art(int set, int line) {
  if (set != CUSTOM_SET) return anm_sprite(BGM_TEXT + 30 * set + line);
  return line <= 0 ? anm_sprite(BGM_TEXT) : line > custom_n ? anm_sprite(BGM_TEXT + BGM_LINES - 1) : -1;
}
/* a CUSTOM song's title where animation anim has the song's name, shrunk to fit */
static void custom_text(int anim, int frame, int line, float fade, float screen_w, float screen_h) {
  float r[4];
  if (line < 1 || line > custom_n || !anm_sprite_rect(anim, frame, anm_sprite(T_BGM_FONT), r)) return;
  const char *s = custom_title(line);
  float px = 2.25f, w = hud_ui_text_width(s, px), x = r[0] * 1.6f, room = 1000.0f - x; /* (the size of the arcade's own titles) */
  if (room < 200.0f) room = 200.0f;
  if (w > room) px *= room / w;
  hud_ui_begin(screen_w, screen_h);
  hud_ui_text_song(s, x, 0.8f * (r[1] + r[3]) - 3.2f - 3.5f * px, px, fade);
  hud_ui_end();
}
'''),

    # the story has a song per race for each arcade source: with CUSTOM, any of the player's
    ("src/menu.c",
     'static int bgm_set(const menu_state *m);\nvoid menu_story_song(menu_state *m, int race) {\n',
     'static int bgm_set(const menu_state *m);\nstatic int custom_n; /* custom bgm */\nvoid menu_story_song(menu_state *m, int race) {\n'),
    ("src/menu.c",
     '  int line = STORYBGM[m->story_pick][race][bgm_set(m)];\n',
     '  if (bgm_set(m) > 2) { m->song = 1 + rand() % custom_n; return; } /* custom bgm */\n'
     '  int line = STORYBGM[m->story_pick][race][bgm_set(m)];\n'),

    # the time zone and BGM select
    ("src/menu.c",
     '  anm_swap name[2] = { { anm_sprite(T_BGM_FONT), anm_sprite(BGM_TEXT + 30 * set + m->sel) },\n'
     '                       { anm_sprite(JID(0x1643)), anm_sprite(BGM_SETS[set].logo) } };\n',
     '  anm_swap name[2] = { { anm_sprite(T_BGM_FONT), bgm_name_art(set, m->sel) }, /* custom bgm */\n'
     '                       { anm_sprite(JID(0x1643)), set == CUSTOM_SET ? -1 : anm_sprite(BGM_SETS[set].logo) } };\n'),
    ("src/menu.c",
     '    draw_day_select(m, clock, fade, bars);\n',
     '    draw_day_select(m, clock, fade, bars);\n'
     '    if (bgm_set(m) == CUSTOM_SET && !ten_pick(m) && (!m->vs.day || m->vs.me == m->vs.picker)) custom_text(ID.day_sound, 0, m->sel, fade, screen_w, screen_h); /* custom bgm */\n'),

    # the race's title page
    ("src/menu.c",
     '  anm_swap snd[2] = { { anm_sprite(T_BGM_FONT), anm_sprite(BGM_TEXT + 30 * set + line) },\n'
     '                      { anm_sprite(T_PRE_LOGO), m->song > 0 ? anm_sprite(BGM_SETS[set].logo) : -1 } };\n',
     '  anm_swap snd[2] = { { anm_sprite(T_BGM_FONT), bgm_name_art(set, line) }, /* custom bgm */\n'
     '                      { anm_sprite(T_PRE_LOGO), m->song > 0 && set != CUSTOM_SET ? anm_sprite(BGM_SETS[set].logo) : -1 } };\n'),
    ("src/menu.c",
     'static void draw_pre(const menu_state *m, float fade) { draw_pre_as(m, fade, 0); }\n',
     '''static void draw_pre(const menu_state *m, float fade) { draw_pre_as(m, fade, 0); }
/* custom bgm: the title over the page just drawn, sliding in with its band */
static void draw_pre_custom(const menu_state *m, float fade, float screen_w, float screen_h) {
  if (bgm_play_set(m) != CUSTOM_SET || ten_pick(m)) return;
  int last = anm_frames(pre_sound_anim) - 1;
  custom_text(pre_sound_anim, m->t < last ? m->t : last, m->song, fade, screen_w, screen_h);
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

    # METER / BGM: a fourth choice in the sound row, there only with songs in mods/music
    ("src/menu.c", '#define CS_DX 150.0f\n',
     '#define CS_DX 150.0f\n'
     '/* custom bgm: a row\'s choices, and their centres (four sit closer) */\n'
     'static int cs_count(int row) { return row == 1 && custom_n > 0 ? 4 : 3; }\n'
     'static float cs_dx(int row) { return cs_count(row) == 4 ? 146.0f : CS_DX; }\n'
     'static float cs_x(int row, int k) { return (cs_count(row) == 4 ? 100.0f : CS_X0) + cs_dx(row) * (float)k; }\n'),
    ("src/menu.c",
     '  return s > 0 && s < 3 && cs_open(m, 1, s) ? s : 0;\n',
     '  return s > 0 && s < cs_count(1) && cs_open(m, 1, s) ? s : 0; /* custom bgm */\n'),
    ("src/menu.c",
     '  if (in->select >= 0) row = in->select / 3, k = in->select % 3;\n  else if (in->dx) k = *v + in->dx;\n  if (k < 0 || k > 2) return;\n',
     '  if (in->select >= 0) row = in->select / 4, k = in->select % 4; /* custom bgm */\n  else if (in->dx) k = *v + in->dx;\n  if (k < 0 || k >= cs_count(row)) return;\n'),
    ("src/menu.c",
     '      for (int k = 0; k < 3; ++k) {\n        float cx = CS_X0 + CS_DX * (float)k;\n'
     '        if (x >= cx - CS_DX * 0.5f && x < cx + CS_DX * 0.5f) in->select = row * 3 + k;\n',
     '      for (int k = 0; k < cs_count(row); ++k) { /* custom bgm */\n        float cx = cs_x(row, k), hw = 0.5f * cs_dx(row);\n'
     '        if (x >= cx - hw && x < cx + hw) in->select = row * 4 + k;\n'),
    ("src/menu.c",
     '      float x = CS_X0 + CS_DX * (float)k, a = !cs_open(m, row, k)',
     '      float x = cs_x(row, k), a = !cs_open(m, row, k)'),
    ("src/menu.c",
     '    for (int k = 0; k < 3; ++k) {\n      float x = CS_X0 + CS_DX * (float)k;\n      if (now[row] == k) {\n',
     '    for (int k = 0; k < cs_count(row); ++k) { /* custom bgm */\n      float x = cs_x(row, k);\n'
     '      if (k == CUSTOM_SET) {\n'
     '        const char *s = "CUSTOM";\n'
     '        hud_ui_text(s, x * k16 - 0.5f * hud_ui_text_width(s, 4.0f), y * k16 - 14.0f, 4.0f, 1, 1, 1, now[row] == k ? 1.0f : 0.4f);\n'
     '      }\n'
     '      if (now[row] == k) {\n'),

    # versus: the picker's CUSTOM line plays this machine's own song of that number; without one, Maxi 3's
    ("src/menu.c", '  if (set > 2) set = 0;\n  m->vs.song_set = set + 1;\n',
     '  if (set > 2 && song > custom_n) set = 0; /* custom bgm */\n  if (set > 2 && !custom_n) set = 0;\n  m->vs.song_set = set + 1;\n'),

    # white letters with a red edge, as the arcade's song titles: red added to the font's black edge, white stays white
    ("src/hud.h", 'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a);\n',
     'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a);\n'
     'void hud_ui_text_song(const char *s, float x, float y, float px, float a); /* custom bgm */\n'),
    ("src/hud.c", 'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a) {\n',
     '''/* custom bgm: a song's title, white with a red edge and no shadow */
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
     'int menu_bgm_set(const menu_state *m);\n/* custom bgm: finds the songs of the game folder\'s mods/music, once at the start; how many */\n'
     'void menu_custom_music(const char *data_dir);\nint menu_custom_count(void);\n'),
    ("src/menu.c", 'int menu_bgm_set(const menu_state *m) { return bgm_set(m); }\n',
     'int menu_bgm_set(const menu_state *m) { return bgm_set(m); }\nint menu_custom_count(void) { return custom_n; } /* custom bgm */\n'),

    ("src/app.c", '  menu_init(&G.menu);\n', '  menu_init(&G.menu);\n  menu_custom_music(G.data_dir); /* custom bgm */\n'),
    # the 32-man level changes song by the rivals beaten
    ("src/app.c",
     '  const signed char *l = TEN_EXT_LINE[s][menu_bgm_set(&G.menu)];\n',
     '  if (menu_bgm_set(&G.menu) > 2) { /* custom bgm */\n'
     '    if (s != stage) stage = s, pick = rand() % menu_custom_count();\n'
     '    return menu_bgm_line(&G.menu, 1 + pick % menu_custom_count());\n'
     '  }\n'
     '  const signed char *l = TEN_EXT_LINE[s][menu_bgm_set(&G.menu)];\n'),
    # the save: CUSTOM on a line of its own, so a build without this mod still reads the car's meter
    ("src/app.c",
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl], label);\n',
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl] > 2 ? 0 : G.menu.sound_car[mk][sl], label);\n'
     '    if (G.menu.sound_car[mk][sl] == 3) fprintf(f, "ccustombgm 1 %s\\n", label); /* custom bgm */\n'),
    ("src/app.c",
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n',
     '    if (sscanf(line, "ccustombgm %d %199[^\\n]", &a, label) == 2) { /* custom bgm */\n'
     '      if (garage_unknown(line, label)) continue;\n'
     '      int mk, c, sl;\n'
     '      if (car_by_label(label, &mk, &c, &sl) && a == 1) G.menu.sound_car[mk][sl] = 3;\n'
     '      continue;\n'
     '    }\n'
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n'),
]


# the first version's title drawing, for a copy that has it installed
V1_TITLE = '''  float px = 4.0f, w = hud_ui_text_width(s, px), x = r[0] * 1.6f, room = 1000.0f - x;
  if (room < 200.0f) room = 200.0f;
  if (w > room) px *= room / w;
  hud_ui_begin(screen_w, screen_h);
  hud_ui_text(s, x, 0.8f * (r[1] + r[3]) - 3.5f * px, px, 1, 1, 1, fade);
'''
V2_TITLE = '''  float px = 2.25f, w = hud_ui_text_width(s, px), x = r[0] * 1.6f, room = 1000.0f - x; /* (the size of the arcade's own titles) */
  if (room < 200.0f) room = 200.0f;
  if (w > room) px *= room / w;
  hud_ui_begin(screen_w, screen_h);
  hud_ui_text_song(s, x, 0.8f * (r[1] + r[3]) - 3.2f - 3.5f * px, px, fade);
'''

# (file, original text, new text); each original must be found exactly once
EDITS_V3 = [
    ("src/menu.c", '#include <sys/stat.h>\n', '#include <sys/stat.h>\n#include <dirent.h> /* custom bgm */\n'),

    ("src/menu.c",
     'static const struct { int lines; const char *const *file; int logo; } BGM_SETS[3] = {\n',
     '''/* custom bgm: the sources after the arcade's three, each the .ogg files of a folder of the game's, by name. At most 28 songs: a versus sends the
 * line + 2 in 5 bits, the source in the 3 above */
#define CUSTOM_SET 3 /* the first of them */
#define MOD_SETS 2
#define CUSTOM_MAX 28
static const struct { const char *dir, *name; } MOD_SET[MOD_SETS] = { { "mods/music", "CUSTOM" }, { "mods/music-wmmt4", "WMMT4" } };
static char CUSTOM_PATH[MOD_SETS][CUSTOM_MAX][96], CUSTOM_TITLE[MOD_SETS][CUSTOM_MAX][64];
static const char *CUSTOM_FILE[MOD_SETS][CUSTOM_MAX + 2]; /* RANDOM first, NO BGM last */
static int custom_n[MOD_SETS];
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
  { 2, CUSTOM_FILE[0], -1 }, { 2, CUSTOM_FILE[1], -1 }, /* custom bgm */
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
void menu_custom_music(const char *data_dir) {
  for (int s = 0; s < MOD_SETS; ++s) custom_scan(data_dir, s);
}
/* the picture of a set's line: the player's have only RANDOM's and NO BGM's (Maxi 3's), their songs are written (custom_text) */
static int bgm_name_art(int set, int line) {
  if (set < CUSTOM_SET) return anm_sprite(BGM_TEXT + 30 * set + line);
  return line <= 0 ? anm_sprite(BGM_TEXT) : line > set_songs(set) ? anm_sprite(BGM_TEXT + BGM_LINES - 1) : -1;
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
     '    if (bgm_set(m) >= CUSTOM_SET && !ten_pick(m) && (!m->vs.day || m->vs.me == m->vs.picker)) custom_text(ID.day_sound, 0, bgm_set(m), m->sel, fade, screen_w, screen_h); /* custom bgm */\n'),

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
  custom_text(pre_sound_anim, m->t < last ? m->t : last, bgm_play_set(m), m->song, fade, screen_w, screen_h);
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
     '/* custom bgm: a row\'s choices (a source of the player\'s only with songs), how many, and their centres (more than three sit closer) */\n'
     '#define CS_MAX (CUSTOM_SET + MOD_SETS)\n'
     'static int cs_shown(int row, int k) { return k >= 0 && (k < 3 || (row == 1 && set_songs(k) > 0)); }\n'
     'static int cs_place(int row, int k) {\n  int n = 0;\n  for (int i = 0; i < k; ++i) n += cs_shown(row, i);\n  return n;\n}\n'
     'static int cs_count(int row) { return cs_place(row, CS_MAX); }\n'
     'static float cs_dx(int row) { return cs_count(row) > 4 ? 118.0f : cs_count(row) == 4 ? 146.0f : CS_DX; }\n'
     'static float cs_x(int row, int k) { return (cs_count(row) > 4 ? 84.0f : cs_count(row) == 4 ? 100.0f : CS_X0) + cs_dx(row) * (float)cs_place(row, k); }\n'),
    ("src/menu.c",
     '  return s > 0 && s < 3 && cs_open(m, 1, s) ? s : 0;\n',
     '  return s > 0 && cs_shown(1, s) && cs_open(m, 1, s) ? s : 0; /* custom bgm */\n'),
    ("src/menu.c",
     '  if (in->select >= 0) row = in->select / 3, k = in->select % 3;\n  else if (in->dx) k = *v + in->dx;\n  if (k < 0 || k > 2) return;\n',
     '  if (in->select >= 0) row = in->select / CS_MAX, k = in->select % CS_MAX; /* custom bgm */\n'
     '  else if (in->dx)\n    for (k = (row ? bgm_set(m) : *v) + in->dx; k >= 0 && k < CS_MAX && !cs_shown(row, k);) k += in->dx > 0 ? 1 : -1;\n'
     '  if (k < 0 || k >= CS_MAX || !cs_shown(row, k)) return;\n'),
    ("src/menu.c",
     '      for (int k = 0; k < 3; ++k) {\n        float cx = CS_X0 + CS_DX * (float)k;\n'
     '        if (x >= cx - CS_DX * 0.5f && x < cx + CS_DX * 0.5f) in->select = row * 3 + k;\n',
     '      for (int k = 0; k < CS_MAX; ++k) { /* custom bgm */\n        if (!cs_shown(row, k)) continue;\n        float cx = cs_x(row, k), hw = 0.5f * cs_dx(row);\n'
     '        if (x >= cx - hw && x < cx + hw) in->select = row * CS_MAX + k;\n'),
    ("src/menu.c", 'h = anm_sprite_height(s), sc = row ? 0.9f : 0.75f;\n',
     'h = anm_sprite_height(s), sc = row ? (cs_count(1) > 4 ? 0.72f : 0.9f) : 0.75f; /* custom bgm */\n'),
    ("src/menu.c",
     '      float x = CS_X0 + CS_DX * (float)k, a = !cs_open(m, row, k)',
     '      float x = cs_x(row, k), a = !cs_open(m, row, k)'),
    ("src/menu.c",
     '    for (int k = 0; k < 3; ++k) {\n      float x = CS_X0 + CS_DX * (float)k;\n      if (now[row] == k) {\n'
     '        float x0 = (x - 64.0f) * k16, y0 = (y - 30.0f) * k16, w = 128.0f * k16, h = 60.0f * k16;\n',
     '    for (int k = 0; k < CS_MAX; ++k) { /* custom bgm */\n      if (!cs_shown(row, k)) continue;\n'
     '      float x = cs_x(row, k), half = cs_count(row) > 4 ? 56.0f : 64.0f;\n'
     '      if (k >= CUSTOM_SET) {\n'
     '        const char *s = MOD_SET[k - CUSTOM_SET].name;\n'
     '        float px = cs_count(row) > 4 ? 3.5f : 4.0f;\n'
     '        hud_ui_text(s, x * k16 - 0.5f * hud_ui_text_width(s, px), y * k16 - 3.5f * px, px, 1, 1, 1, now[row] == k ? 1.0f : 0.4f);\n'
     '      }\n'
     '      if (now[row] == k) {\n'
     '        float x0 = (x - half) * k16, y0 = (y - 30.0f) * k16, w = 2.0f * half * k16, h = 60.0f * k16;\n'),

    # versus: the picker's line of a player's source plays this machine's own song of that number; without one, Maxi 3's
    ("src/menu.c", 'set = pick >> 5 & 3;\n  if (set > 2) set = 0;\n',
     'set = pick >> 5 & 7; /* custom bgm */\n  if (set > 2 && (!set_songs(set) || song > set_songs(set))) set = 0;\n'),

    # white letters with a red edge, as the arcade's song titles: red added to the font's black edge, white stays white
    ("src/hud.h", 'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a);\n',
     'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a);\n'
     'void hud_ui_text_song(const char *s, float x, float y, float px, float a); /* custom bgm */\n'),
    ("src/hud.c", 'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a) {\n',
     '''/* custom bgm: a song's title, white with a red edge and no shadow */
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
     'int menu_bgm_set(const menu_state *m);\n/* custom bgm: finds the songs of the game folder\'s mods/music and mods/music-wmmt4, once at the start; how many the car\'s source has */\n'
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
    # the save: the player's sources (1 CUSTOM, 2 WMMT4) on a line of its own, so a build without this mod still reads the car's meter
    ("src/app.c",
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl], label);\n',
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl] > 2 ? 0 : G.menu.sound_car[mk][sl], label);\n'
     '    if (G.menu.sound_car[mk][sl] > 2) fprintf(f, "ccustombgm %d %s\\n", G.menu.sound_car[mk][sl] - 2, label); /* custom bgm */\n'),
    ("src/app.c",
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n',
     '    if (sscanf(line, "ccustombgm %d %199[^\\n]", &a, label) == 2) { /* custom bgm */\n'
     '      if (garage_unknown(line, label)) continue;\n'
     '      int mk, c, sl;\n'
     '      if (car_by_label(label, &mk, &c, &sl) && a >= 1 && a <= 2) G.menu.sound_car[mk][sl] = (signed char)(2 + a);\n'
     '      continue;\n'
     '    }\n'
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n'),
]

# (file, original text, new text); each original must be found exactly once
EDITS_V4 = [
    ("src/menu.c", '#include <sys/stat.h>\n', '#include <sys/stat.h>\n#include <dirent.h> /* custom bgm */\n'),

    ("src/menu.c",
     'static const struct { int lines; const char *const *file; int logo; } BGM_SETS[3] = {\n',
     '''/* custom bgm: the sources after the arcade's three, each the .ogg files of a folder of the game's, by name. At most 28 songs: a versus sends the
 * line + 2 in 5 bits, the source in the 3 above */
#define CUSTOM_SET 3 /* the first of them */
#define MOD_SETS 2
#define CUSTOM_MAX 28
static const struct { const char *dir, *name; } MOD_SET[MOD_SETS] = { { "mods/music", "CUSTOM" }, { "mods/music-wmmt4", "WMMT4" } };
static char CUSTOM_PATH[MOD_SETS][CUSTOM_MAX][96], CUSTOM_TITLE[MOD_SETS][CUSTOM_MAX][64];
static const char *CUSTOM_FILE[MOD_SETS][CUSTOM_MAX + 2]; /* RANDOM first, NO BGM last */
static int custom_n[MOD_SETS];
static char custom_dir[1024]; /* (the data folder) */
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
  { 2, CUSTOM_FILE[0], -1 }, { 2, CUSTOM_FILE[1], -1 }, /* custom bgm */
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
void menu_custom_music(const char *data_dir) {
  snprintf(custom_dir, sizeof custom_dir, "%s", data_dir);
  for (int s = 0; s < MOD_SETS; ++s) custom_scan(data_dir, s);
}
/* the picture of a set's line: the player's have only RANDOM's and NO BGM's (Maxi 3's), their songs are written (custom_text) */
static int bgm_name_art(int set, int line) {
  if (set < CUSTOM_SET) return anm_sprite(BGM_TEXT + 30 * set + line);
  return line <= 0 ? anm_sprite(BGM_TEXT) : line > set_songs(set) ? anm_sprite(BGM_TEXT + BGM_LINES - 1) : -1;
}
/* a player's source's logo (its folder's logo.png) in the middle of (x, y), at most w x h, on the 640 x 480 screen; between hud_ui_begin and _end. 0: none */
static int custom_logo(int set, float x, float y, float w, float h, float a, int dim) {
  char p[1200];
  snprintf(p, sizeof p, "%s/../%s/logo.png", custom_dir, MOD_SET[set - CUSTOM_SET].dir);
  return hud_ui_logo(set - CUSTOM_SET, p, x * 1.6f, y * 1.6f, w * 1.6f, h * 1.6f, a, dim);
}
/* the same where animation anim has the source's logo (the arcade's own are up to 76 x 34 there) */
static void custom_logo_at(int anim, int frame, int sprite, int set, float fade, float screen_w, float screen_h) {
  float r[4];
  if (set < CUSTOM_SET || !anm_sprite_rect(anim, frame, anm_sprite(sprite), r)) return;
  hud_ui_begin(screen_w, screen_h);
  custom_logo(set, 0.5f * (r[0] + r[2]), 0.5f * (r[1] + r[3]), 76.0f, 34.0f, fade, 0);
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
     'static const int CS_ORDER[CS_MAX] = { 0, 1, 2, 4, 3 };\n'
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
     '      if (k >= CUSTOM_SET && !custom_logo(k, x, y, 110.0f, 50.0f, now[row] == k ? show : 0.4f * show, now[row] != k)) {\n'
     '        const char *s = MOD_SET[k - CUSTOM_SET].name;\n'
     '        hud_ui_text(s, x * k16 - 0.5f * hud_ui_text_width(s, 4.0f), y * k16 - 14.0f, 4.0f, 1, 1, 1, now[row] == k ? show : 0.4f * show);\n'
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
     '/* custom bgm: the picture in the file path (read once for each slot, 0 or 1), its empty edges cut, fitted into maxw x maxh about (cx, cy); dim: in greys.\n'
     ' * 0 if there is none */\n'
     'int hud_ui_logo(int slot, const char *path, float cx, float cy, float maxw, float maxh, float a, int dim);\n'),
    ("src/hud.c", 'float hud_ui_text(const char *s, float x, float y, float px, float r, float g, float b, float a) {\n',
     '''/* custom bgm: the picture reader, where this version of the game does not have it here already (since 1.3.3 it does, for mods/nameplate) */
#ifndef STBI_INCLUDE_STB_IMAGE_H
#define STB_IMAGE_STATIC
#define STBI_ONLY_PNG
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"
#endif
/* custom bgm: a soundtrack's logo, a PNG of the player's */
int hud_ui_logo(int slot, const char *path, float cx, float cy, float maxw, float maxh, float a, int dim) {
  static struct { int tried; hud_sprite s[2]; } L[2]; /* (as it is, and in greys) */
  if (slot < 0 || slot > 1 || !tex_prog) return 0;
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
  draw_k(s, cx, cy, 0, maxw / s->w < maxh / s->h ? maxw / s->w : maxh / s->h);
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
     'int menu_bgm_set(const menu_state *m);\n/* custom bgm: finds the songs of the game folder\'s mods/music and mods/music-wmmt4, once at the start; how many the car\'s source has */\n'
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
    # the save: the player's sources (1 CUSTOM, 2 WMMT4) on a line of its own, so a build without this mod still reads the car's meter
    ("src/app.c",
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl], label);\n',
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl] > 2 ? 0 : G.menu.sound_car[mk][sl], label);\n'
     '    if (G.menu.sound_car[mk][sl] > 2) fprintf(f, "ccustombgm %d %s\\n", G.menu.sound_car[mk][sl] - 2, label); /* custom bgm */\n'),
    ("src/app.c",
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n',
     '    if (sscanf(line, "ccustombgm %d %199[^\\n]", &a, label) == 2) { /* custom bgm */\n'
     '      if (garage_unknown(line, label)) continue;\n'
     '      int mk, c, sl;\n'
     '      if (car_by_label(label, &mk, &c, &sl) && a >= 1 && a <= 2) G.menu.sound_car[mk][sl] = (signed char)(2 + a);\n'
     '      continue;\n'
     '    }\n'
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n'),
]

# (file, original text, new text); each original must be found exactly once
EDITS_V5 = [
    ("src/menu.c", '#include <sys/stat.h>\n', '#include <sys/stat.h>\n#include <dirent.h> /* custom bgm */\n'),

    ("src/menu.c",
     'static const struct { int lines; const char *const *file; int logo; } BGM_SETS[3] = {\n',
     '''/* custom bgm: the sources after the arcade's three, each the .ogg files of a folder of the game's, by name. At most 28 songs: a versus sends the
 * line + 2 in 5 bits, the source in the 3 above */
#define CUSTOM_SET 3 /* the first of them */
#define MOD_SETS 3
#define CUSTOM_MAX 28
static const struct { const char *dir, *name; } MOD_SET[MOD_SETS] = { { "mods/music", "CUSTOM" }, { "mods/music-wmmt4", "WMMT4" }, { "mods/music-wmmt5", "WMMT5" } };
static char CUSTOM_PATH[MOD_SETS][CUSTOM_MAX][96], CUSTOM_TITLE[MOD_SETS][CUSTOM_MAX][64];
static const char *CUSTOM_FILE[MOD_SETS][CUSTOM_MAX + 2]; /* RANDOM first, NO BGM last */
static int custom_n[MOD_SETS];
static char custom_dir[1024]; /* (the data folder) */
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
  { 2, CUSTOM_FILE[0], -1 }, { 2, CUSTOM_FILE[1], -1 }, { 2, CUSTOM_FILE[2], -1 }, /* custom bgm */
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
void menu_custom_music(const char *data_dir) {
  snprintf(custom_dir, sizeof custom_dir, "%s", data_dir);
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
     'static const int CS_ORDER[CS_MAX] = { 0, 1, 2, 4, 5, 3 };\n'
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
     '        const char *s = MOD_SET[k - CUSTOM_SET].name;\n'
     '        hud_ui_text(s, x * k16 - 0.5f * hud_ui_text_width(s, 4.0f), y * k16 - 14.0f, 4.0f, 1, 1, 1, now[row] == k ? show : 0.4f * show);\n'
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
     'int menu_bgm_set(const menu_state *m);\n/* custom bgm: finds the songs of the game folder\'s mods/music, mods/music-wmmt4 and mods/music-wmmt5, once at the start; how many the car\'s source has */\n'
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
    # the save: the player's sources (1 CUSTOM, 2 WMMT4, 3 WMMT5) on a line of its own, so a build without this mod still reads the car's meter
    ("src/app.c",
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl], label);\n',
     '    fprintf(f, "ccheck %d %d %s\\n", G.menu.meter_car[mk][sl], G.menu.sound_car[mk][sl] > 2 ? 0 : G.menu.sound_car[mk][sl], label);\n'
     '    if (G.menu.sound_car[mk][sl] > 2) fprintf(f, "ccustombgm %d %s\\n", G.menu.sound_car[mk][sl] - 2, label); /* custom bgm */\n'),
    ("src/app.c",
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n',
     '    if (sscanf(line, "ccustombgm %d %199[^\\n]", &a, label) == 2) { /* custom bgm */\n'
     '      if (garage_unknown(line, label)) continue;\n'
     '      int mk, c, sl;\n'
     '      if (car_by_label(label, &mk, &c, &sl) && a >= 1 && a <= 3) G.menu.sound_car[mk][sl] = (signed char)(2 + a);\n'
     '      continue;\n'
     '    }\n'
     '    if (sscanf(line, "cbonus %d %199[^\\n]", &a, label) == 2) {\n'),
]
