-- Exercise the original hybrid control law with a small test transmission.
package.preload["powertrain/torqueConverter"]=function()
  return {new=function()
    return {torqueUpdate=function(d) d.outputTorque1=150 end,
      reset=function() end,setMode=function() end}
  end}
end
local d=dofile("src/ukmx5HybridCoupler.lua").new({})
d.parent={outputAV1=0,idleAV=80,ignitionCoef=1,starterEngagedCoef=0,
  setIgnition=function(s,v)s.ignitionCoef=v end,
  activateStarter=function(s)s.starterEngagedCoef=1 end,
  deactivateStarter=function(s)s.starterEngagedCoef=0 end}
d.ukBattery={storedEnergy=25000000,energyCapacity=49680000}
d.outputAV1=80
d.children={{gearIndex=1,mode="drive",maxGearIndex=6}}
d.ukTestInputs={ignitionLevel=2,throttle=.25,brake=0}
log=function()end
local function step(n)
  for i=1,n do d:torqueUpdate(.01) end
end
step(5)
assert(d.ukTestInputs.ukEVMode==1 and d.parent.ignitionCoef==0)
assert(d.outputTorque1>0 and d.ukBattery.storedEnergy<25000000)
assert(type(d.ukTestInputs.ukBatteryKWh)=="number")
assert(d.ukTestInputs.ukBatteryKWh>=6.8 and d.ukTestInputs.ukBatteryKWh<=6.95)
local start=d.ukBattery.storedEnergy
d.ukTestInputs.throttle=0
d.ukTestInputs.brake=.5
step(5)
assert(d.outputTorque1<0 and d.ukBattery.storedEnergy>start)
d.ukTestInputs.brake=0
d.ukTestInputs.throttle=.9
step(5)
assert(d.ukTestInputs.ukEVMode==0 and d.parent.ignitionCoef==1)
assert(d.outputTorque1<=367)
d.ukTestInputs.throttle=.1
step(710)
assert(d.ukTestInputs.ukEVMode==1 and d.parent.ignitionCoef==0)

