// Íslenska í skjalið: setur íslensku á allan texta og stíla og lagar gæsalappir.
// Ein ⌘Z afturkallar allt.
#target indesign
(function () {
    if (!app.documents.length) { alert("Opnaðu skjal fyrst."); return; }
    var doc = app.activeDocument;
    var lang = app.languagesWithVendors.itemByName("Icelandic");
    if (!lang.isValid) { alert("Íslensk orðskipting er ekki uppsett."); return; }
    if (!confirm("Setja íslensku á allan texta og stíla og laga gæsalappir í\n„" + doc.name + "“?", false, "Íslenska í skjalið")) return;
    var r = {};
    app.doScript(function () { run(doc, lang, r); }, ScriptLanguage.JAVASCRIPT, undefined, UndoModes.ENTIRE_SCRIPT, "Íslenska í skjalið");
    alert("Íslenska í skjalið\n\n" + r.p + " málsgreinastílar og " + r.c + " stafastílar á íslensku\nAllur texti á íslensku\n" + r.q + " gæsalappir lagaðar\n\n⌘Z afturkallar.");

    function run(doc, lang, r) {
        try { doc.textPreferences.typographersQuotes = true; } catch (e) {}
        try {
            var dl = doc.languages.itemByName("Icelandic");
            if (dl.isValid) { dl.hyphenationVendor = "Hunspell"; try { dl.spellingVendor = "Hunspell"; } catch (e) {} dl.doubleQuotes = "„“"; dl.singleQuotes = "‚‘"; }
        } catch (e) {}
        try { doc.textDefaults.appliedLanguage = lang; } catch (e) {}

        r.p = 0; r.c = 0; r.q = 0;
        var ps = doc.allParagraphStyles;
        for (var i = 1; i < ps.length; i++) {
            try { if (ps[i].appliedLanguage.name !== "Icelandic") { ps[i].appliedLanguage = lang; r.p++; } } catch (e) {}
        }
        var cs = doc.allCharacterStyles;
        for (var j = 1; j < cs.length; j++) {
            try { var l = cs[j].appliedLanguage; if (l && l.name && l.name !== "Icelandic") { cs[j].appliedLanguage = lang; r.c++; } } catch (e) {}
        }
        var st = doc.stories;
        try { st.everyItem().texts.everyItem().appliedLanguage = lang; } catch (e) {}
        try { st.everyItem().tables.everyItem().cells.everyItem().texts.everyItem().appliedLanguage = lang; } catch (e) {}
        try { st.everyItem().footnotes.everyItem().texts.everyItem().appliedLanguage = lang; } catch (e) {}

        // Gæsalappir
        // 1) beinar " : settar aftur inn með Typographer's Quotes -> „ “
        app.findTextPreferences = NothingEnum.NOTHING; app.changeTextPreferences = NothingEnum.NOTHING;
        app.findTextPreferences.findWhat = "\""; app.changeTextPreferences.changeTo = "\"";
        try { r.q += doc.changeText().length; } catch (e) {}
        app.findTextPreferences = NothingEnum.NOTHING; app.changeTextPreferences = NothingEnum.NOTHING;
        // 2) enskar “…” og ‘…’, og „…” með rangri lokagæsalöpp
        var g = [
            ["(?<![^\\s(\\[—–])“([^“”„\\r]*)”", "„$1“"],
            ["„([^“”„\\r]*)”", "„$1“"],
            ["(?<![^\\s(\\[—–])‘([^‘’‚\\r]*?)’(?![\\l\\u\\d])", "‚$1‘"]
        ];
        for (var k = 0; k < g.length; k++) {
            app.findGrepPreferences = NothingEnum.NOTHING; app.changeGrepPreferences = NothingEnum.NOTHING;
            app.findGrepPreferences.findWhat = g[k][0]; app.changeGrepPreferences.changeTo = g[k][1];
            try { r.q += doc.changeGrep().length; } catch (e) {}
        }
        app.findGrepPreferences = NothingEnum.NOTHING; app.changeGrepPreferences = NothingEnum.NOTHING;
    }
})();
