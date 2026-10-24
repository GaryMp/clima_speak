# -*- coding: UTF-8 -*-

def _(arg):
	return arg

addon_info = {
	"addon_name": "climaspeak",
	# Translators: Summary for this add-on
	"addon_summary": _("ClimaSpeak"),
	# Translators: Long description to be shown for this add-on on add-on information from add-ons manager
	"addon_description": _("""Add-on to announce weather information."""),
	"addon_version": "2026.03.20",
	"addon_author": "Gary Darío Muñoz Peña",
	"addon_url": "https://github.com/GaryMp/clima_speak",
	"addon_sourceURL": "https://github.com/GaryMp/clima_speak",
	"addon_docFileName": "readme.html",
	"addon_minimumNVDAVersion": "2019.3",
	"addon_lastTestedNVDAVersion": "2025.3",
	"addon_updateChannel": None,
	"addon_license": "GPL 2",
	"addon_licenseURL": "https://www.gnu.org/licenses/old-licenses/gpl-2.0.html",
}

pythonSources = ["addon/globalPlugins/climaspeak/*.py"]
i18nSources = pythonSources + ["buildVars.py"]
excludedFiles = []
baseLanguage = "en"
markdownExtensions = []
