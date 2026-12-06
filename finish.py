"""Personalise the UK preset and generate its reflective-style registration plates."""
import json
import math
import re
from registration import alphabet, plate_texture

PRESET="uk_premium_phev_4wd"
CONFIG_NAME="Premium 1.6T 253 PS Plug-in Hybrid 4WD 6AT (7 seats, UK, 2025)"
MODEL_TITLE="2025 Hyundai SANTA FE "+CONFIG_NAME.split(" (")[0]+" (7 seats, UK)"
PAINT_NAME="Terracotta Orange Solid (ZGE)"
PAINT={"baseColor":[0.73,0.335,0.174,1],"metallic":0.0,"roughness":0.42,"clearcoat":1.0,"clearcoatRoughness":0.1}
DESCRIPTION=("UK-market, right-hand-drive, five-door, seven-seat Premium in Terracotta Orange Solid (ZGE). "
             "1,598 cc turbo petrol plug-in hybrid, six-speed automatic and four-wheel drive. "
             "Hyundai rates the 2025 UK powertrain at 253 PS (186.1 kW) and 367 Nm combined. "
             "The simulation models a 13.8 kWh battery, 72 kW motor, mph instruments and 255/45 R20 tyres. "
             "Cabin geometry, hybrid controls, audio and screen colour are approximations.")


def prepare(car,plate,font_path=None,chart=None,glyphs=None):
    if not re.fullmatch(r"[A-Z]{2}[0-9]{2} [A-Z]{3}",plate):
        raise ValueError("Use a current-format UK registration such as AB24 CDE")
    glyphs=alphabet(chart) if glyphs is None else glyphs
    config=car/(PRESET+".pc")
    data=json.loads(config.read_text())
    data["licenseName"]=plate
    data["paints"][0]=PAINT
    mats={}
    parts={}
    geometries=[]
    scenes=[]
    materials=[]
    effects=[]
    for rear in (False,True):
        axle="R" if rear else "F"
        mat="ukmx5_reg_"+axle
        slot="santafek_licenseplate_"+axle
        group="santafek_bumper_"+axle
        texture=mat+".png"
        plate_texture(plate,rear,glyphs).save(car/texture)
        mats[mat]={"name":mat,"mapTo":mat,"class":"Material","version":1.5,"doubleSided":True,"Stages":[{"baseColorMap":"/vehicles/santafek/"+texture,"roughnessFactor":0.38}, {}, {}, {}]}
        data["parts"][slot]=mat
        parts[mat]={"information":{"name":"UK rear registration plate" if rear else "UK front registration plate"},"slotType":slot,"flexbodies":[["mesh","[group]:","nonFlexMaterials"],[mat,[group]]]}
        # Use the donor's EU plate locations. Read left to right while facing each bumper.
        y,z=(2.507,.44) if rear else (-2.304,.51)
        side=1 if rear else -1
        tilt=math.radians(11 if rear else 0)
        corners=((.256,-.051,-90),(.256,.051,0),(-.256,.051,90),(-.256,-.051,180))
        rim=[(cx+.004*math.cos(math.radians(start+15*i)),cz+.004*math.sin(math.radians(start+15*i))) for cx,cz,start in corners for i in range(7)]
        pts=[];uv=[];norm=[];indices=[]
        def vertex(xx,zz,depth,normal):
            pts.extend((-side*xx,y-math.sin(tilt)*zz-side*depth,z+math.cos(tilt)*zz))
            uv.extend((xx/.52+.5,zz/.11+.5))
            norm.extend(normal)
            return len(pts)//3-1
        front_normal=(0,side*math.cos(tilt),side*math.sin(tilt))
        centre=vertex(0,0,0,front_normal)
        front=[vertex(x,z0,0,front_normal) for x,z0 in rim]
        for i,first in enumerate(front):
            j=(i+1)%len(front)
            indices.extend((centre,first,front[j]))
            xx,zz=rim[i];nx,nz=rim[j]
            normal=(-side*(nz-zz),0,xx-nx)
            length=math.hypot(normal[0],normal[2])
            edge_normal=tuple(q/length for q in normal)
            a,b,c,d=(vertex(xx,zz,0,edge_normal),vertex(xx,zz,.002,edge_normal),vertex(nx,nz,.002,edge_normal),vertex(nx,nz,0,edge_normal))
            indices.extend((a,b,c,a,c,d))
        def source(tag,values,coords):
            flat=" ".join(f"{v:.7g}" for v in values)
            params="".join(f'<param name="{a}" type="float"/>' for a in coords)
            return f'<source id="{mat}{tag}"><float_array id="{mat}{tag}A" count="{len(values)}">{flat}</float_array><technique_common><accessor source="#{mat}{tag}A" count="{len(values)//len(coords)}" stride="{len(coords)}">{params}</accessor></technique_common></source>'
        geometries.append(f'<geometry id="{mat}G"><mesh>'+source("pos",pts,"XYZ")+source("uv",uv,"ST")+source("norm",norm,"XYZ")+f'<vertices id="{mat}V"><input semantic="POSITION" source="#{mat}pos"/></vertices><triangles count="{len(indices)//3}" material="{mat}"><input semantic="VERTEX" source="#{mat}V" offset="0"/><input semantic="NORMAL" source="#{mat}norm" offset="0"/><input semantic="TEXCOORD" source="#{mat}uv" offset="0" set="0"/><p>{" ".join(map(str,indices))}</p></triangles></mesh></geometry>')
        scenes.append(f'<node id="{mat}" name="{mat}"><instance_geometry url="#{mat}G"><bind_material><technique_common><instance_material symbol="{mat}" target="#{mat}M"/></technique_common></bind_material></instance_geometry></node>')
        materials.append(f'<material id="{mat}M" name="{mat}"><instance_effect url="#{mat}FX"/></material>')
        effects.append(f'<effect id="{mat}FX"><profile_COMMON><technique sid="common"><lambert><diffuse><color>1 1 1 1</color></diffuse></lambert></technique></profile_COMMON></effect>')
    (car/"ukmx5_reg.dae").write_text('<?xml version="1.0"?><COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1"><asset><unit meter="1" name="meter"/><up_axis>Z_UP</up_axis></asset><library_effects>'+''.join(effects)+'</library_effects><library_materials>'+''.join(materials)+'</library_materials><library_geometries>'+''.join(geometries)+'</library_geometries><library_visual_scenes><visual_scene id="regScene">'+''.join(scenes)+'</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#regScene"/></scene></COLLADA>',encoding="utf-8")
    (car/"ukmx5_reg.materials.json").write_text(json.dumps(mats,indent=2))
    (car/"ukmx5_reg.jbeam").write_text(json.dumps(parts,indent=2))
    config.write_text(json.dumps(data,indent=2))
    meta_file=car/("info_"+PRESET+".json")
    meta={"Brand":"Hyundai","Configuration":CONFIG_NAME,"Config Type":"Custom","Body Style":"SUV",
          "Drivetrain":"AWD","Transmission":"Automatic","Propulsion":"Hybrid","Fuel Type":"Gasoline",
          "Description":DESCRIPTION,"Years":{"min":2025,"max":2025},
          "paints":{PAINT_NAME:PAINT},"defaultPaintName1":PAINT_NAME}
    meta_file.write_text(json.dumps(meta,indent=2))
