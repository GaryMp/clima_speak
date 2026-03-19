# -*- coding: utf-8 -*-
# ClimaSpeak
# An NVDA add-on to announce weather information
# By: Gary Darío Muñoz Peña
# Copyright (C) 2026 Gary Darío Muñoz Peña
# This file is covered by the GNU General Public License.

import globalPluginHandler
import globalVars
import wx
import gui
from gui.settingsDialogs import SettingsPanel
from gui import guiHelper
import ui
import config
import addonHandler
import languageHandler
from scriptHandler import script
import threading
import json
import time
import os
import wave as _wave
import nvwave
from urllib.request import urlopen
from urllib.parse import quote
import queueHandler

addonHandler.initTranslation()


def getAddon():
	return addonHandler.getCodeAddon()


Addon = getAddon()
SOUNDS_DIR = os.path.join(os.path.dirname(__file__), "sounds")


def initConfiguration():
	confspec = {
		"city": "string(default='')",
		"units": "string(default='metric')",
		"play_sounds": "boolean(default=True)",
		"periodic_interval": "integer(default=0)",
	}
	config.conf.spec[Addon.name] = confspec


initConfiguration()

if globalVars.appArgs.secure:
	GlobalPlugin = globalPluginHandler.GlobalPlugin

# Reference to running plugin instance (used by settings panel to restart timer)
_plugin_instance = None

# Interval options: (label_key, minutes)
INTERVAL_OPTIONS = [0, 15, 30, 60, 120, 180, 360]

# Cache
_weatherCache = None
_cacheTime = 0
CACHE_DURATION = 600  # 10 minutes

WEATHER_CODE_SOUNDS = {
	'sunny':   'sunny.wav',
	'cloudy':  'cloudy.wav',
	'rainy':   'rain.wav',
	'stormy':  'stormy.wav',
	'snowy':   'snowy.wav',
	'foggy':   'foggy.wav',
	'drizzle': 'drizzle.wav',
}


def _getWeatherCategory(code):
	code = int(code)
	if code == 113:
		return 'sunny'
	elif code in (116, 119, 122):
		return 'cloudy'
	elif code in (143, 248, 260):
		return 'foggy'
	elif code in (200, 386, 389, 392, 395):
		return 'stormy'
	elif code in (227, 230, 323, 326, 329, 332, 335, 338, 368, 371, 374, 377):
		return 'snowy'
	elif code in (263, 266, 281, 284, 311, 314, 317, 320):
		return 'drizzle'
	else:
		return 'rainy'


def _getWavDuration(path):
	try:
		with _wave.open(path, 'r') as wf:
			return wf.getnframes() / float(wf.getframerate())
	except Exception:
		return 2.0


def fetchWeather():
	global _weatherCache, _cacheTime
	now = time.time()
	if _weatherCache is not None and (now - _cacheTime) < CACHE_DURATION:
		return _weatherCache
	city = config.conf[Addon.name]["city"].strip()
	units = config.conf[Addon.name]["units"]
	lang = languageHandler.getLanguage().split('_')[0]
	location = quote(city) if city else ""
	url = "https://wttr.in/{}?format=j1&lang={}".format(location, lang)
	try:
		with urlopen(url, timeout=10) as response:
			data = json.loads(response.read().decode('utf-8'))
		_weatherCache = (data, units)
		_cacheTime = now
		return (data, units)
	except Exception:
		return None


def parseWeather(data_tuple):
	if not data_tuple:
		return None
	data, units = data_tuple
	try:
		current = data['data']['current_condition'][0]
		if units == 'metric':
			temp = current['temp_C']
			feels = current['FeelsLikeC']
			wind = current['windspeedKmph']
			unit_symbol = u'°C'
			wind_unit = 'km/h'
		else:
			temp = current['temp_F']
			feels = current['FeelsLikeF']
			wind = current['windspeedMiles']
			unit_symbol = u'°F'
			wind_unit = 'mph'
		humidity = current['humidity']
		lang = languageHandler.getLanguage().split('_')[0]
		lang_key = 'lang_{}'.format(lang)
		if lang_key in current and current[lang_key]:
			desc = current[lang_key][0]['value']
		else:
			desc = current['weatherDesc'][0]['value']
		return {
			'temp': temp,
			'feels': feels,
			'humidity': humidity,
			'wind': wind,
			'desc': desc,
			'unit': unit_symbol,
			'wind_unit': wind_unit,
			'weather_code': current['weatherCode'],
		}
	except (KeyError, IndexError):
		return None


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self):
		global _plugin_instance
		super(globalPluginHandler.GlobalPlugin, self).__init__()
		gui.NVDASettingsDialog.categoryClasses.append(ClimaSettingsPanel)
		_plugin_instance = self
		self._timer = wx.Timer()
		self._timer.Bind(wx.EVT_TIMER, self._onPeriodicTimer)
		self._startTimer()

	def terminate(self):
		global _plugin_instance
		self._timer.Stop()
		_plugin_instance = None
		super(GlobalPlugin, self).terminate()
		gui.settingsDialogs.NVDASettingsDialog.categoryClasses.remove(ClimaSettingsPanel)

	def _startTimer(self):
		self._timer.Stop()
		minutes = config.conf[Addon.name]["periodic_interval"]
		if minutes > 0:
			self._timer.Start(minutes * 60 * 1000)

	def _onPeriodicTimer(self, event):
		# Translators: Full weather summary message announced periodically.
		self._announce(lambda r: _("Condition: {desc}. Temperature: {temp}{unit}, feels like {feels}{unit}. Humidity: {humidity}%. Wind: {wind} {wind_unit}.").format(**r))

	def _announce(self, get_message):
		"""Background worker: fetch → play sound → pause 120ms → speak."""
		# Translators: Error message when weather cannot be retrieved.
		error_msg = _("Could not get weather information. Check your internet connection.")
		def worker():
			result = parseWeather(fetchWeather())
			if not result:
				queueHandler.queueFunction(queueHandler.eventQueue, ui.message, error_msg)
				return
			if config.conf[Addon.name]["play_sounds"]:
				category = _getWeatherCategory(result['weather_code'])
				filename = WEATHER_CODE_SOUNDS.get(category)
				if filename:
					path = os.path.join(SOUNDS_DIR, filename)
					if os.path.isfile(path):
						duration = _getWavDuration(path)
						nvwave.playWaveFile(path)
						time.sleep(duration + 0.12)
			message = get_message(result)
			queueHandler.queueFunction(queueHandler.eventQueue, ui.message, message)
		threading.Thread(target=worker, daemon=True).start()

	@script(
		# Translators: Description of the script in Input Gestures dialog.
		description=_("Announce full weather summary"),
		# Translators: Category in Input Gestures dialog.
		category=_("Weather"),
	)
	def script_weatherSummary(self, gesture):
		# Translators: Full weather summary message.
		self._announce(lambda r: _("Condition: {desc}. Temperature: {temp}{unit}, feels like {feels}{unit}. Humidity: {humidity}%. Wind: {wind} {wind_unit}.").format(**r))

	@script(
		# Translators: Description of the script in Input Gestures dialog.
		description=_("Announce current temperature"),
		# Translators: Category in Input Gestures dialog.
		category=_("Weather"),
	)
	def script_weatherTemperature(self, gesture):
		# Translators: Temperature message.
		self._announce(lambda r: _("Temperature: {temp}{unit}, feels like {feels}{unit}.").format(**r))

	@script(
		# Translators: Description of the script in Input Gestures dialog.
		description=_("Announce weather condition"),
		# Translators: Category in Input Gestures dialog.
		category=_("Weather"),
	)
	def script_weatherCondition(self, gesture):
		self._announce(lambda r: r['desc'])

	@script(
		# Translators: Description of the script in Input Gestures dialog.
		description=_("Announce wind speed and humidity"),
		# Translators: Category in Input Gestures dialog.
		category=_("Weather"),
	)
	def script_weatherWind(self, gesture):
		# Translators: Wind and humidity message.
		self._announce(lambda r: _("Wind: {wind} {wind_unit}. Humidity: {humidity}%.").format(**r))

	@script(
		# Translators: Description of the script in Input Gestures dialog.
		description=_("Announce the location being used for weather"),
		# Translators: Category in Input Gestures dialog.
		category=_("Weather"),
	)
	def script_weatherLocation(self, gesture):
		city = config.conf[Addon.name]["city"].strip()
		if city:
			# Translators: Announces the city configured by the user. {city}=city name.
			ui.message(_("Weather configured for: {city}.").format(city=city))
		else:
			# Translators: Message when no city is configured and location is automatic.
			ui.message(_("Weather location: automatic detection based on your IP address."))


class ClimaSettingsPanel(SettingsPanel):
	# Translators: Title of the ClimaSpeak settings panel in NVDA settings.
	title = _("ClimaSpeak")

	def makeSettings(self, settingsSizer):
		sHelper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
		# Translators: Label for the city text field in settings.
		self.cityField = sHelper.addLabeledControl(
			_("City (leave empty for automatic detection):"),
			wx.TextCtrl,
		)
		self.cityField.SetValue(config.conf[Addon.name]["city"])
		# Translators: Label for the units choice in settings.
		self.unitsChoice = sHelper.addLabeledControl(
			_("Temperature units:"),
			wx.Choice,
			# Translators: Options for temperature units.
			choices=[_("Celsius (°C)"), _("Fahrenheit (°F)")],
		)
		self.unitsChoice.SetSelection(0 if config.conf[Addon.name]["units"] == "metric" else 1)
		# Translators: Checkbox to enable or disable weather sounds.
		self.playSoundsChk = sHelper.addItem(wx.CheckBox(self, label=_("Play weather sounds")))
		self.playSoundsChk.SetValue(config.conf[Addon.name]["play_sounds"])
		# Translators: Label for the periodic announcement interval choice.
		self.intervalChoice = sHelper.addLabeledControl(
			_("Announce weather automatically every:"),
			wx.Choice,
			choices=[
				# Translators: Option to disable periodic weather announcements.
				_("Disabled"),
				# Translators: Periodic interval options.
				_("15 minutes"), _("30 minutes"), _("1 hour"),
				_("2 hours"), _("3 hours"), _("6 hours"),
			],
		)
		current = config.conf[Addon.name]["periodic_interval"]
		idx = INTERVAL_OPTIONS.index(current) if current in INTERVAL_OPTIONS else 0
		self.intervalChoice.SetSelection(idx)

	def onSave(self):
		global _weatherCache, _cacheTime
		config.conf[Addon.name]["city"] = self.cityField.GetValue()
		config.conf[Addon.name]["units"] = "metric" if self.unitsChoice.GetSelection() == 0 else "imperial"
		config.conf[Addon.name]["play_sounds"] = self.playSoundsChk.GetValue()
		config.conf[Addon.name]["periodic_interval"] = INTERVAL_OPTIONS[self.intervalChoice.GetSelection()]
		_weatherCache = None
		_cacheTime = 0
		if _plugin_instance:
			_plugin_instance._startTimer()
