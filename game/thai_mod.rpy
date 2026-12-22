# Z.A.T.O. Thai translation mod
# To go back to English, delete this file, thai_mod.rpyc and the thai/ folder.
#
# Every line of the script gets its own Thai text, found by its position in the
# script, so two characters saying the same English words can differ in Thai.
# A line whose English no longer matches (after a game update) stays in English.

init 999 python:
    def _thai_apply():
        import json, hashlib
        def same(text, fp):
            return text is not None and hashlib.md5(text.encode("utf-8")).hexdigest()[:8] == fp
        nm = renpy.game.script.namemap
        stats = [0, 0]
        def rows(fn):
            return json.loads(renpy.file(fn).read().decode("utf-8"))
        for f, ts, sn, fp, th in rows("thai/lines_th.json"):
            node = nm.get((f, ts, sn))
            if node is not None and same(getattr(node, "what", None), fp):
                node.what = th
                stats[0] += 1
            else:
                stats[1] += 1
        for f, ts, sn, fp, th in rows("thai/texts_th.json"):
            node = nm.get((f, ts, sn))
            spec = getattr(node, "imspec", None)
            if spec and len(spec[0]) == 2 and spec[0][0] == "text" and same(spec[0][1], fp):
                node.imspec = (("text", th),) + tuple(spec[1:])
                stats[0] += 1
            else:
                stats[1] += 1
        renpy.log("Thai mod: %d lines applied, %d not matched" % tuple(stats))
        return stats

    thai_mod_stats = _thai_apply()

    # use the real bold font: faked bold pushes Thai tone marks sideways
    for _thai_it in (False, True):
        config.font_replacement_map["fonts/SarabunZATO-Regular.ttf", True, _thai_it] = ("fonts/SarabunZATO-Bold.ttf", False, _thai_it)
    a.name = "{font=fonts/SarabunZATO-Regular.ttf}[[อาสยา]"
    i.name = "{font=fonts/SarabunZATO-Regular.ttf}[[อีรา]"
    m.name = "{font=fonts/SarabunZATO-Regular.ttf}[[มารีนา]"
    gr.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เด็กผู้หญิง]"
    g.name = "{font=fonts/SarabunZATO-Regular.ttf}[[วาดิม]"
    tc.name = "{font=fonts/SarabunZATO-Regular.ttf}[[คุณครู]"
    t.name = "{font=fonts/SarabunZATO-Regular.ttf}[[โทสยา]"
    c.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เพือนร่วมชัน A]"
    cb.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เพือนร่วมชัน B]"
    cc.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เพือนร่วมชัน C]"
    cd.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เพือนร่วมชัน D]"
    q.name = "{font=fonts/SarabunZATO-Regular.ttf}[[???]"
    mm.name = "{font=fonts/SarabunZATO-Regular.ttf}[[แม่]"
    d.name = "{font=fonts/SarabunZATO-Regular.ttf}[[พ่อ]"
    lb.name = "{font=fonts/SarabunZATO-Regular.ttf}[[บรรณารักษ์]"
    l.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เลฟ]"
    k.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เด็ก]"
    w.name = "{font=fonts/SarabunZATO-Regular.ttf}[[ผู้หญิง]"
    mc.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เพือนร่วมชันของมารีนา]"
    aa.name = "{font=fonts/SarabunZATO-Regular.ttf}[[ฉัน]"
    tt.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เด็กผู้หญิง]"
    bb.name = "{font=fonts/SarabunZATO-Regular.ttf}[[เด็กผู้ชาย]"
    up.name = "{font=fonts/SarabunZATO-Regular.ttf}[[นักเรียน A]"
    ud.name = "{font=fonts/SarabunZATO-Regular.ttf}[[นักเรียน B]"

    # Asya's portrait covers the right end of the text box (from x=935).
    # Her text starts at x=268, so wrap it before the portrait.
    a.what_args["xsize"] = 652

    # places that drop or escape font tags: the log, save page names, pop-up notices
    gui.history_allow_tags = set(gui.history_allow_tags) | {"font"}
    for _thai_st in ("page_label_text", "notify_text"):
        getattr(style, _thai_st).font = "fonts/SarabunZATO-Regular.ttf"

    # menus and settings: replace entries in the engine's own string table
    def _thai_ui():
        import json
        table = renpy.game.script.translator.strings[None].translations
        table.update(json.loads(renpy.file("thai/ui_th.json").read().decode("utf-8")))
    _thai_ui()
