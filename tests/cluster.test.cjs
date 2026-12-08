'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const {DASH_ELECTRICS, DASH_CUSTOM_MODULES, GAUGE_MODULE, mergeDashModules} =
  require('../src/uk-dash.cjs');

const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'src', 'ukmx5_cluster.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

function dashboard() {
  const nodes = new Map();
  const document = {
    getElementById(id) {
      if (!nodes.has(id)) nodes.set(id, {textContent: '', style: {}});
      return nodes.get(id);
    }
  };
  const sandbox = {document};
  vm.runInNewContext(script, sandbox);
  return {sandbox, nodes};
}

function read(nodes, id) {
  return nodes.get(id).textContent;
}

function count(text, token) {
  return text.split(token).length - 1;
}

test('every electric read is declared', () => {
  const reads = new Set([...script.matchAll(/\be\.([A-Za-z_]\w*)/g)].map(match => match[1]));
  for (const name of reads) {
    assert.ok(DASH_ELECTRICS.includes(name), name + ' is not declared in displayData.electrics');
  }
  assert.ok(reads.has('rpmTacho'));
  assert.ok(!reads.has('rpm'));
  assert.ok(reads.has('gearIndex'));
  const modules = new Set([...script.matchAll(/\benv\.([A-Za-z_]\w*)/g)].map(match => match[1]));
  for (const name of modules) {
    assert.ok(DASH_CUSTOM_MODULES.some(([module, property]) =>
      module === 'environmentData' && property === name), name + ' is not requested');
  }
});

test('cluster shows live values', () => {
  const {sandbox, nodes} = dashboard();
  sandbox.updateData({
    electrics: {
      wheelspeed: 44.704, rpmTacho: 2500, gear: 'D', gearIndex: 3,
      ukEVMode: 1, ukElectricPowerKW: 12.34, ukBatteryPercent: 42.4,
      ukBatteryKWh: 13.8, fuel: 0.5, odometer: 1609.344
    },
    customModules: {environmentData: {temperatureEnv: 21.5}}
  });
  assert.equal(read(nodes, 'speed'), '100');
  assert.equal(read(nodes, 'rpm'), '2500');
  assert.equal(read(nodes, 'gear'), 'D');
  assert.equal(read(nodes, 'mode'), 'EV');
  assert.equal(read(nodes, 'power'), '12.3');
  assert.equal(read(nodes, 'soc'), '42%');
  assert.equal(read(nodes, 'kwh'), '13.8 kWh');
  assert.equal(read(nodes, 'fuelpct'), '50%');
  assert.equal(read(nodes, 'odo'), '1');
  assert.equal(read(nodes, 'temp'), '21.5°C');
  assert.equal(nodes.get('bar').style.width, '42.4%');
  assert.equal(nodes.get('fuelbar').style.width, '50%');
});

test('gear uses the string then the index', () => {
  const {sandbox, nodes} = dashboard();
  for (const [electric, expected] of [
    [{gear: 'P', gearIndex: 0}, 'P'],
    [{gear: '', gearIndex: -1}, 'R'],
    [{gear: '', gearIndex: 0}, 'N'],
    [{gear: '', gearIndex: 3}, '3']
  ]) {
    sandbox.updateData({electrics: electric});
    assert.equal(read(nodes, 'gear'), expected);
  }
});

test('rpm comes from rpmTacho only', () => {
  const {sandbox, nodes} = dashboard();
  sandbox.updateData({electrics: {rpm: 3000}});
  assert.equal(read(nodes, 'rpm'), '--');
  sandbox.updateData({electrics: {rpmTacho: 3000}});
  assert.equal(read(nodes, 'rpm'), '3000');
});

test('odometer and modes use exact conversions', () => {
  const {sandbox, nodes} = dashboard();
  sandbox.updateData({electrics: {odometer: 3218688}});
  assert.equal(read(nodes, 'odo'), '2000');
  sandbox.updateData({electrics: {ukEVMode: 0, ukElectricPowerKW: 12}});
  assert.equal(read(nodes, 'mode'), 'HYBRID');
  sandbox.updateData({electrics: {ukEVMode: 1, ukElectricPowerKW: -2}});
  assert.equal(read(nodes, 'mode'), 'REGEN');
});

test('missing electrics show dashes not zeros', () => {
  const {sandbox, nodes} = dashboard();
  sandbox.updateData({});
  for (const id of ['speed', 'rpm', 'gear', 'mode', 'power', 'odo']) {
    assert.equal(read(nodes, id), '--', id);
  }
  assert.equal(read(nodes, 'soc'), '--%');
  assert.equal(read(nodes, 'kwh'), '-- kWh');
  assert.equal(read(nodes, 'fuelpct'), '--%');
  assert.equal(read(nodes, 'temp'), '--°C');
  assert.equal(nodes.get('bar').style.width, '0%');
  assert.equal(nodes.get('fuelbar').style.width, '0%');
});

test('merge declares every read, adds the module and dedupes', () => {
  const donor = `{
    "controller": [
      ["fileName"],
      ["gauges/genericGauges", {"name": "gauge"}]
    ],
    "gauge": {
      "configuration": {"htmlPath": "gauges_screen/gauges_screen.html"},
      "displayData": {
        "electrics": [
          "signal_L",
          "fuel",
          "rpm"
        ]
      }
    }
  }`;
  const merged = mergeDashModules(donor);
  for (const name of DASH_ELECTRICS) {
    assert.equal(count(merged, JSON.stringify(name)), 1, name);
  }
  assert.equal(count(merged, JSON.stringify(GAUGE_MODULE)), 1);
  assert.ok(merged.includes('"customModules": [["environmentData","temperatureEnv"]]'));
  assert.equal(mergeDashModules(merged), merged);
});

test('merge keeps an existing module pair', () => {
  const donor = `{"controller":[["fileName"],["gauges/genericGauges"]],
    "gauge":{"displayData":{"electrics":["fuel"],
      "customModules":[["environmentData","time"]]}}}`;
  const merged = mergeDashModules(donor);
  assert.match(merged, /\["environmentData","time"\]/);
  assert.match(merged, /\["environmentData","temperatureEnv"\]/);
  assert.equal(mergeDashModules(merged), merged);
});

test('merge rejects a dash without lists', () => {
  assert.throws(() => mergeDashModules('{"gauge":{"displayData":{}}}'),
                /no electrics list/);
  assert.throws(() => mergeDashModules('{"gauge":{"displayData":{"electrics":["fuel"]}}}'),
                /controller list/);
});
