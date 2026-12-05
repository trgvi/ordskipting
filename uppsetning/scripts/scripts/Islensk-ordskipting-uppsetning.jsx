// Íslensk orðskipting fyrir InDesign: stillir InDesign einu sinni eftir uppsetningu.
// Orðskipting: Hunspell, íslenskar gæsalappir og íslenska sjálfgefin í nýjum skjölum.
(function () {
    var KEY = "is.ordskipting.uppsett", VER = "1.9.2";
    try {
        if (app.extractLabel(KEY) === VER) return;
        var l = app.languagesWithVendors.itemByName("Icelandic");
        if (!l.isValid) return;
        try { l.hyphenationVendor = "Hunspell"; } catch (e) {}
        try { l.spellingVendor = "Hunspell"; } catch (e) {}
        try { l.doubleQuotes = "„“"; l.singleQuotes = "‚‘"; } catch (e) {}
        try { app.textPreferences.typographersQuotes = true; } catch (e) {}
        try { app.textDefaults.appliedLanguage = l; } catch (e) {}
        app.insertLabel(KEY, VER);
    } catch (e) {}
})();
