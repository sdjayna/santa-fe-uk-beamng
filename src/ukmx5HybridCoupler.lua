-- Parallel motor on the transmission input. The standard gearbox and AWD transfer case carry both torque sources.
local stock = require("powertrain/torqueConverter")
local M = {outputPorts = stock.outputPorts, deviceCategories = stock.deviceCategories, requiredExternalInertiaOutputs = stock.requiredExternalInertiaOutputs}
local abs, min, max = math.abs, math.min, math.max

local function install(device)
  local converterTorque = device.torqueUpdate
  device.torqueUpdate = function(d, dt)
    local engine = d.parent
    local battery = d.ukBattery or energyStorage.getStorage("ukTractionBattery")
    if not battery or not engine then
      converterTorque(d, dt)
      return
    end
    d.ukBattery = battery
    local e = d.ukTestInputs or electrics.values
    local gear = d.children and d.children[1]
    local engaged = gear and (gear.gearIndex or 0) ~= 0 and gear.mode ~= "park" and gear.mode ~= "neutral"
    local ready = (e.ignitionLevel or 0) >= 2 and not d.isBroken and not engine.isBroken
    local pedal = min(1, max(0, e.throttle or 0))
    local brake = min(1, max(0, e.brake or 0))
    local soc = battery.storedEnergy / battery.energyCapacity
    if not d.ukAnnounced then
      log("I", "SantaFeUK", string.format("UK PHEV ready: battery %.1f kWh, motor 72 kW, forward gears %d",battery.energyCapacity/3600000,gear and gear.maxGearIndex or 0))
      d.ukAnnounced = true
    end
    if ready and (pedal > 0.60 or soc < 0.16) then d.ukHold = 7 end
    d.ukHold = max(0, d.ukHold-dt)
    local hybrid = ready and (d.ukHold > 0 or soc < 0.18)
    if ready and not hybrid then
      if engine.ignitionCoef ~= 0 or engine.starterEngagedCoef > 0 then engine:setIgnition(0) end
    elseif hybrid then
      if engine.ignitionCoef == 0 then engine:setIgnition(1) end
      d.ukStartDelay = max(0,d.ukStartDelay-dt)
      if engine.outputAV1 < engine.idleAV * 0.55 and d.ukStartDelay == 0 and engine.starterEngagedCoef == 0 then
        engine:activateStarter()
        d.ukStartDelay = 1.8
      elseif engine.outputAV1 > engine.idleAV * 0.85 and engine.starterEngagedCoef > 0 then engine:deactivateStarter() end
    end
    converterTorque(d,dt)
    if not hybrid then d.outputTorque1 = 0; d.torqueDiff = 0; d.lockupClutchAngle = 0 end
    local omega = abs(d.outputAV1)
    local electric = 0
    if ready and engaged and soc > 0.025 and brake < 0.05 then
      local request = hybrid and pedal or min(pedal / 0.60,1)
      local motorLimit = min(304,72000/max(omega,1))
      local combinedLimit = min(367,186100/max(omega,1))
      electric = min(request * motorLimit, max(0, combinedLimit - max(0,d.outputTorque1)))
    end
    if ready and engaged and brake > 0.02 and d.outputAV1 > 4 and soc < 0.995 then
      electric = -min(120*brake,35000/omega)
    end
    local work = electric * d.outputAV1
    local power = work >= 0 and (work/0.91) or (work*0.80)
    if ready then power = power + 420 + abs(electric)*0.90 end
    battery.storedEnergy = min(battery.energyCapacity, max(0, battery.storedEnergy-power*dt))
    d.outputTorque1 = d.outputTorque1 + electric
    e.ukBatteryPercent = 100*soc
    e.ukBatteryKWh = battery.storedEnergy/3600000
    e.ukElectricPowerKW = work*0.001
    e.ukEVMode = (ready and not hybrid) and 1 or 0
  end
end

function M.new(data)
  local d = stock.new(data)
  local reset, setMode = d.reset,d.setMode
  local function clear()
    d.ukBattery=nil
    d.ukHold=0
    d.ukStartDelay=0
    d.ukAnnounced=false
  end
  clear()
  install(d)
  d.reset=function(self,...)
    reset(self,...)
    clear()
    install(self)
  end
  d.setMode=function(self,...)
    setMode(self,...)
    install(self)
  end
  return d
end
return M