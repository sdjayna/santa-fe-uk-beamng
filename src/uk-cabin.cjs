const fs = require('node:fs');
const path = require('node:path');
const root = __dirname;
const vehicle = path.join(root, 'vehicle-source');
const out = path.join(root, 'uk-package', 'vehicles', 'santafek');
fs.mkdirSync(out, {recursive:true});
const dae = fs.readFileSync(path.join(vehicle,'santafek.dae'),'utf8');
const bodyMeshes = ['santafek_dash','santafek_gg','santafek_dec','santafek_gauges_screen','santafek_gauges_screen.002'];
const movingMeshes = ['santafek_steer','santafek_brakepedal','santafek_gaspedal','santafek_signalstalk','santafek_needle_speedo','santafek_needle_tacho','santafek_wiperstalk','santafek_needle_fuel','santafek_needle_temp'];
const nodes = new Map(Array.from(dae.matchAll(/(<node\b[^>]*\bname="([^"]+)"[^>]*>[\s\S]*?<\/node>)/g), m=>[m[2],m[1]]));
const geometries = new Map(Array.from(dae.matchAll(/(<geometry id="([^"]+)"[^>]*>[\s\S]*?<\/geometry>)/g),m=>[m[2],m[1]]));
const exported=[], geometryList=[], nodeList=[];
const uk=n=>'ukmx5_'+n.replaceAll('.','_');
for(const n of [...bodyMeshes,...movingMeshes,'santafek_seat_FL','santafek_seat_FR']){
  if(!nodes.has(n))continue;
  let node=nodes.get(n);
  const geomID=node.match(/<instance_geometry url="#([^"]+)"/)[1];
  let geo=geometries.get(geomID);
  let matrix=node.match(/<matrix[^>]*>([^<]+)/)[1].split(/\s+/).map(Number);
  if(n.includes('_seat_F')){
    const sign=n.endsWith('L')?1:-1;
    geo=geo.replace(/(<float_array id="[^"]+-positions-array"[^>]*>)([^<]+)(<\/float_array>)/g,(_,a,values,b)=>a+values.trim().split(/\s+/).map((v,i)=>Number((Number(v)*[0.82,0.77,0.78][i%3]+[-0.015*sign,1.79,0.25][i%3]).toFixed(7))).join(' ')+b);
  }else if(bodyMeshes.includes(n)&&n!=='santafek_dash'){
    // The instrument cluster is a distinct panel. Move it as a unit to retain the printed numerals, textures and needle sweep.
    geo=geo.replace(/(<float_array id="[^"]+-positions-array"[^>]*>)([^<]+)(<\/float_array>)/g,(_,a,values,b)=>a+values.trim().split(/\s+/).map((v,i)=>i%3===0?Number((Number(v)-0.8975644).toFixed(7)):v).join(' ')+b);
  }else if(bodyMeshes.includes(n)){
    if(matrix.some((v,i)=>Math.abs(v-(i%5===0?1:0))>0.000001))throw Error(n+' has a non-identity mesh transform');
    // Reflection reverses the polygon winding. Restore it so the cabin is lit from the correct side.
    geo=geo.replace(/(<float_array id="[^"]+-(positions|normals)-array"[^>]*>)([^<]+)(<\/float_array>)/g,(_,a,kind,values,b)=>a+values.trim().split(/\s+/).map((v,i)=>i%3===0?String(-Number(v)):v).join(' ')+b);
    geo=geo.replace(/<triangles\b[\s\S]*?<\/triangles>/g,tri=>{
      const stride=1+Math.max(...Array.from(tri.matchAll(/<input[^>]+offset="(\d+)"/g),m=>+m[1]));
      return tri.replace(/<p>([^<]*)<\/p>/,(_,data)=>{
        const ind=data.trim().split(/\s+/);
        if(ind.length%(stride*3))throw Error('Triangle stride');
        for(let i=0;i<ind.length;i+=3*stride)for(let k=0;k<stride;k++)[ind[i+stride+k],ind[i+2*stride+k]]=[ind[i+2*stride+k],ind[i+stride+k]];
        return '<p>'+ind.join(' ')+'</p>';
      });
    });
    if(/screen|_gg$/.test(n))geo=geo.replace(/(<float_array id="[^"]+-map-\d+-array"[^>]*>)([^<]+)(<\/float_array>)/g,(_,a,values,b)=>a+values.trim().split(/\s+/).map((v,i)=>i%2===0?String(Number((1-Number(v)).toFixed(7))):v).join(' ')+b);
  }else{
    // Translate the object's pivot as well as its visible geometry. Keep pedal order, stalk sides and dial rotation.
    matrix[3]-=0.8975644;
    node=node.replace(/(<matrix[^>]*>)[^<]+/,(_,a)=>a+matrix.join(' '));
  }
  const meshId=uk(n)+'-mesh';
  geo=geo.split(geomID).join(meshId).replace(/(<geometry[^>]* name=")[^"]+/,(_,a)=>a+uk(n));
  node=node.replace(/<node[^>]*>/,'<node id="'+uk(n)+'" name="'+uk(n)+'" type="NODE">').replace('#'+geomID,'#'+meshId);
  geometryList.push(geo);nodeList.push(node);exported.push(n);
}
if(exported.length<10)throw Error('Missing cabin meshes '+exported);
const library=tag=>dae.match(new RegExp('<'+tag+'[\\s\\S]*?</'+tag+'>'))?.[0]||'';
const header=dae.slice(0,dae.indexOf('</asset>')+8);
fs.writeFileSync(path.join(out,'ukmx5_cabin.dae'),header+'\n'+library('library_images')+library('library_effects')+library('library_materials')+'<library_geometries>'+geometryList.join('\n')+'</library_geometries><library_visual_scenes><visual_scene id="ukmx5_cabinscene" name="ukmx5_cabinscene">'+nodeList.join('\n')+'</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#ukmx5_cabinscene"/></scene></COLLADA>');
fs.writeFileSync(path.join(root,'uk-mesh-names.json'),JSON.stringify(exported));
console.log('Cabin mesh objects:',exported.join(', '));