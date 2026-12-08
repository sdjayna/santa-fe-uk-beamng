const fs=require('node:fs'),path=require('node:path');
const {mergeDashModules}=require('./uk-dash.cjs');
const w=__dirname, v=path.join(w,'vehicle-source'), out=path.join(w,'uk-package','vehicles','santafek');
const fileName='uk_premium_phev_4wd';
const pc=JSON.parse(fs.readFileSync(path.join(v,'[KR] 2.5 Prestige AWD.pc')));
const meshes=JSON.parse(fs.readFileSync(path.join(w,'uk-mesh-names.json'))).filter(m=>!m.includes('_seat_F'));
const parts=[];
function part(file,id,slot,label,edit){
  const s=fs.readFileSync(path.isAbsolute(file)?file:path.join(v,file),'utf8');
  const p=s.indexOf('\n"'+id+'"');
  if(p<0)throw Error(id);
  const tail=s.slice(p+1);
  const end=tail.slice(1).search(/\r?\n"[\w.]+":\s*\{/);
  let obj=(end<0?tail.replace(/\s*}\s*$/,''):tail.slice(0,end+1)).trim().replace(/,\s*$/,'');
  const dest='ukmx5_'+id.replaceAll('.','_');
  obj=obj.replace('"'+id+'"','"'+dest+'"').replace(/("name"\s*:\s*)"[^"]+"/,(_,p)=>p+JSON.stringify(label));
  if(edit)obj=edit(obj);
  if(!obj.endsWith('}'))throw Error('Invalid part boundary '+id);
  parts.push(obj);
  pc.parts[slot]=dest;
  return dest;
}
function meshRef(obj){return obj.split('\n').map(line=>{
  if(!line.trimStart().startsWith('['))return line;
  const row = line.match(/^(\s*\[\s*")([^"]+)("\s*,\s*)(?:"([^"]+)"|(\[))/);
  if(!row)return line;
  const prop = /^(steering|brake|throttle|turnsignal|wipers|wheelspeed|rpm|fuel|oiltemp)$/.test(row[2]);
  const m = prop ? row[4] : (row[5] ? row[2] : null);
  if(meshes.includes(m))return line.replace('"'+m+'"','"ukmx5_'+m.replaceAll('.','_')+'"');
  return line;
}).join('\n');}
function side(s){return s.replace(/(l+|r+)$/,a=>a[0]==='l'?'r'.repeat(a.length):'l'.repeat(a.length))}
part('santafek_interior.jbeam','santafek_dash_wagon','santafek_dash_wagon','UK right-hand-drive dashboard',s=>meshRef(s).replace('["dsh5", 0.4','["dsh5", -0.4').replace(/(\["dsh5",\s*")(\w+)("\])/g,(_,a,id,b)=>a+side(id)+b).replace(/(^\s*\["(?:brake|throttle|turnsignal|wipers)"[^\n]+$)/gm,line=>line).split('\n').map(line=>{
  if(/^\s*\["(?:hazard|esc|handbrake|start)", ""/.test(line)){
    const vectors=[...line.matchAll(/\{"x":([-\d.]+)/g)]; const shift=vectors.at(-1);
    if(shift && shift.index>0){const offset=1.0-Number(shift[1]);line=line.slice(0,shift.index)+line.slice(shift.index).replace(shift[0],'{"x":'+Number(offset.toFixed(4)));}
  }
  return line;
}).join('\n'));
part('santafek_steeringwheels.jbeam','santafek_steer','santafek_steer','UK steering wheel',meshRef);
part('santafek_gauges.jbeam','santafek_gauges_imperial','skin_gauges','UK mph instruments',meshRef);
part('santafek_interior.jbeam','santafek_seat_FL','santafek_seat_FL','Front seating with UK driver camera',s=>s.replace(/^[ \t]*\["dash",[^\r\n]+/m,'        ["driver", -0.449, 0.244, 1.34, 55, "f1rr","f2l","f3rr","f4rr","f4l",[], {"rightHandCamera":true,"rightHandDoor":true,"beamDeform":5001000,"beamStrength":"FLT_MAX"}],'));
function calibrateSteeringRack(source) {
  // Calibrated on the loaded UK chassis against the 11.6 m kerb-to-kerb circle.
  // The donor linkage needs slightly different travel at the two ends of the rack.
  const leftTravel = 0.14994;
  const rightTravel = 0.15300;
  const hydros = /("fh6[rl]"\s*,\s*"fx5[rl]"\s*,\s*\{\s*)"factor"\s*:\s*(-?)0\.14\s*,\s*"steeringWheelLock"\s*:\s*510\b/g;
  let matched = 0;
  const fitted = source.replace(hydros, (_, row, negative) => {
    matched++;
    const shorten = negative ? rightTravel : leftTravel;
    const extend = negative ? leftTravel : rightTravel;
    const limits = {
      inLimit: Number((1 - shorten).toFixed(5)),
      outLimit: Number((1 + extend).toFixed(5)),
      inputFactor: negative ? -1 : 1,
      steeringWheelLock: 455.4
    };
    return row + JSON.stringify(limits).slice(1, -1);
  });
  if (matched !== 2) throw Error('Expected both original Santa Fe steering rack hydros');
  return fitted;
}
part('santafek_suspension_F.jbeam','santafek_steering','santafek_steering','UK steering rack (2.53 turns)',calibrateSteeringRack);
function hybridPetrol(s) {
  const curve='"torque":[["rpm","torque"],[0,0],[650,120],[1000,200],[1500,265],[3500,265],[4000,255],[4500,240],[5000,220],[5500,204.2],[6000,175],[6400,120]],';
  return s.replace(/"torque":\[[\s\S]*?\n\s*\],/, curve)
    .replace('"maxRPM":7000','"maxRPM":6400').replace('"uiName":"Engine"','"uiName":"1.6 T-GDi"')
    .replace(/("mainGain":\s*)-12\.5/, '$1-16').replace(/("mainGain":\s*)2\.5/, '$1-12')
    .replace(/("lowShelfGain":\s*)3,/, '$1-2,').replace(/("lowShelfGain":\s*)-12,/, '$1-18,')
    .replace(/("highShelfGain":\s*)7,/, '$1-2,')
    .replace(/("(?:instant|sustained|shift)AfterFireVolumeCoef":\s*)[\d.]+/g, (_,key)=>key+'0')
    .replace(/("(?:starterVolume(?:Exhaust)?|shutOffVolume(?:Engine|Exhaust))":\s*)0\.76/g, (_,key)=>key+'0.30');
}
part('etk_engine_i4_2.0_petrol.jbeam','santafek_engine_i4_2.5','santafek_engine','Smartstream 1.6 T-GDi petrol engine',hybridPetrol);
function zeroBoost(s) {
  // The published curve is the turbo engine's delivered torque, so the donor
  // turbo runs fully open and adds no boost on top of it.
  const fitted = s.replace(/"wastegateStart"\s*:\s*[\d.]+/, '"wastegateStart":0')
                 .replace(/"wastegateLimit"\s*:\s*[\d.]+/, '"wastegateLimit":0')
                 .replace('"revLimiterRPM":6500', '"revLimiterRPM":6200');
  if (!/"wastegateStart"\s*:\s*0\b/.test(fitted) || !/"wastegateLimit"\s*:\s*0\b/.test(fitted)) {
    throw Error('Donor ECU lacks a numeric wastegateStart and wastegateLimit');
  }
  return fitted;
}
part('etk_engine_i4_2.0_petrol_ecu.jbeam','santafek_engine_i4_2.0_ecu_150','santafek_engine_i4_2.0_ecu','UK hybrid engine management',zeroBoost);
part('santafek_fueltank.jbeam','santafek_fueltank','santafek_fueltank','47-litre PHEV fuel tank',s=>s.replace('50, 0, 50','47, 0, 47').replace('"fuelCapacity": 50','"fuelCapacity": 47'));
const tr=part(path.join(w,'etk_transmission_stock.jbeam'),'etk_transmission_8A','etk_transmission','UK six-speed hybrid automatic',s=>s.replace('["torqueConverter", "torqueConverter"','["ukmx5HybridCoupler", "torqueConverter"').replace(/"gearRatios":\[[^\]]+\]/,'"gearRatios":[-3.385,0,4.639,2.826,1.841,1.386,1.000,0.772]').replace('"powertrain":','"energyStorage":[["type","name"],["electricBattery","ukTractionBattery"]],\n    "ukTractionBattery":{"batteryCapacity":13.8,"startingCapacity":13.8},\n    "powertrain":'));
for(const axle of ['F','R']){
  const brake='santafek_brake_'+axle;
  part('santafek_brakes.jbeam',brake,brake,'UK Premium 325 mm ventilated disc',s=>
    s.replace(/"brakeDiameter"\s*:\s*[\d.]+/, '"brakeDiameter":0.325'));
  const id='ukmx5_finaldrive_'+axle;
  parts.push('"'+id+'":'+JSON.stringify({information:{name:'PHEV 3.648 final drive'},slotType:'etk_finaldrive_'+axle,['differential_'+axle]:{gearRatio:3.648}}));
  pc.parts['etk_finaldrive_'+axle]=id;
  part('wheels_'+axle+'_6.jbeam','santafek_whe_'+axle+'3','wheel_'+axle+'_5','Premium 20 x 8.5J alloy',s=>s.replace(/"hubRadius"\s*:\s*0\.276/g,'"hubRadius":0.254').replace(/"hubWidth"\s*:\s*0\.215/g,'"hubWidth":0.2159').replace(/"y":0\.99,\s*"z":0\.99/g,'"y":0.9111,"z":0.9111'));
  const tire='santafek_tire'+axle.toLowerCase()+'1';
  part('tires_'+axle+'_18x8_standard.jbeam',tire,tire,'255/45 R20 road tyre',s=>
    s.replace(/"radius"\s*:\s*0\.38/g,'"radius":0.36875')
     .replace(/"tireWidth"\s*:\s*0\.249/g,'"tireWidth":0.255')
     .replace(/"x":0\.985,\s*"y":0\.997,\s*"z":0\.997/g,'"x":1.0087,"y":0.9675,"z":0.9675')
     .replace(/("psi",\s*"Wheels",\s*)30\b/,(_,prefix)=>prefix+'35')
     .replace(/"pressurePSI"\s*:\s*"\$tirepressure_[FR]"/g,()=>'"pressurePSI":"$tirepressure_'+axle+'"'));
  pc.vars ??= {};
  pc.vars['$tirepressure_'+axle]=35;
}
part('santafek_interior.jbeam','santafek_seats_R','santafek_seats_R','UK seven-seat cabin with third row',s=>s.replace('["santafek_seats_R", ["santafek_seats_R", "santafek_floor"]],','["santafek_seats_R", ["santafek_seats_R", "santafek_floor"]],\n         ["ukmx5_santafek_seat_FL", ["santafek_body"]],\n         ["ukmx5_santafek_seat_FR", ["santafek_body"]],'));
const dash=parts.findIndex(p=>p.startsWith('"ukmx5_santafek_dash_wagon"'));
if(dash<0) throw Error('Missing UK dashboard part');
parts[dash]=mergeDashModules(parts[dash].replace('gauges_screen/gauges_screen.html','ukmx5_cluster.html'));
pc.parts.santafek_shifter='santafek_shifter_A';
fs.writeFileSync(path.join(out,'ukmx5_parts.jbeam'),'{\n'+parts.join(',\n')+'\n}');
fs.writeFileSync(path.join(out,fileName+'.pc'),JSON.stringify(pc,null,2));
const luaDir=path.join(out,'lua','powertrain');fs.mkdirSync(luaDir,{recursive:true});fs.copyFileSync(path.join(w,'ukmx5HybridCoupler.lua'),path.join(luaDir,'ukmx5HybridCoupler.lua'));
console.log(parts.length+' UK-specific parts and configuration created.');
