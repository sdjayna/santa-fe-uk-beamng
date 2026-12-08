'use strict';
const DASH_ELECTRICS = Object.freeze([
  'gear', 'gearIndex', 'rpmTacho', 'fuel', 'odometer', 'wheelspeed',
  'ukBatteryPercent', 'ukEVMode', 'ukElectricPowerKW', 'ukBatteryKWh'
]);
const DASH_CUSTOM_MODULES = Object.freeze([['environmentData', 'temperatureEnv']]);
const GAUGE_MODULE = 'gauges/customModules/environmentData';

function bounds(text, key) {
  const match = new RegExp('"' + key + '"\\s*:\\s*\\[').exec(text);
  if (!match) return null;
  const open = match.index + match[0].length - 1;
  let depth = 0;
  for (let i = open; i < text.length; i++) {
    const ch = text[i];
    if (ch === '[') depth++;
    else if (ch === ']') {
      depth--;
      if (depth === 0) return {open, close: i};
    }
  }
  throw Error('Unclosed "' + key + '" list');
}

function comments(text) {
  return text.replace(/\/\/[^\n]*|\/\*[\s\S]*?\*\//g, '');
}

function addElectrics(text) {
  const range = bounds(text, 'electrics');
  if (!range) throw Error('Dash displayData has no electrics list');
  let content = text.slice(range.open + 1, range.close);
  const declared = comments(content);
  for (const name of DASH_ELECTRICS) {
    if (declared.includes(JSON.stringify(name))) continue;
    content += (content.trim() ? ', ' : '') + JSON.stringify(name);
  }
  return text.slice(0, range.open + 1) + content + text.slice(range.close);
}

function addCustomModules(text) {
  const range = bounds(text, 'customModules');
  if (!range) {
    const electrics = bounds(text, 'electrics');
    if (!electrics) throw Error('Dash displayData has no electrics list');
    return text.slice(0, electrics.close + 1) +
      ', "customModules": ' + JSON.stringify(DASH_CUSTOM_MODULES) +
      text.slice(electrics.close + 1);
  }
  let content = text.slice(range.open + 1, range.close);
  for (const [module, property] of DASH_CUSTOM_MODULES) {
    const pair = new RegExp('\\[\\s*' + JSON.stringify(module) + '\\s*,\\s*' +
                            JSON.stringify(property) + '\\s*\\]');
    if (pair.test(comments(content))) continue;
    content += (content.trim() ? ', ' : '') + JSON.stringify([module, property]);
  }
  return text.slice(0, range.open + 1) + content + text.slice(range.close);
}

function addController(text) {
  let range = bounds(text, 'controller');
  if (!range) range = bounds(text, 'controllers');
  if (!range) throw Error('Dash has no controller list for ' + GAUGE_MODULE);
  let content = text.slice(range.open + 1, range.close);
  if (comments(content).includes(GAUGE_MODULE)) return text;
  content += (content.trim() ? ', ' : '') + '[' + JSON.stringify(GAUGE_MODULE) + ']';
  return text.slice(0, range.open + 1) + content + text.slice(range.close);
}

function mergeDashModules(source) {
  return addController(addCustomModules(addElectrics(source)));
}

module.exports = {DASH_ELECTRICS, DASH_CUSTOM_MODULES, GAUGE_MODULE, mergeDashModules};
