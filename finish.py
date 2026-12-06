"""Personalise the UK preset and generate its reflective-style registration plates."""
import json
import math
import re
from PIL import Image, ImageDraw, ImageFont

PRESET="uk_premium_phev_4wd"
PAINT={"baseColor":[0.73,0.335,0.174,1],"metallic":0.0,"roughness":0.42,"clearcoat":1.0,"clearcoatRoughness":0.1}


def plate_texture(text,back,font_path):
    image=Image.new("RGB",(1040,222),"#f1c846" if back else "#f5f4ec")
    face=None
    for name in (font_path,"DejaVuSans-Bold.ttf","arialbd.ttf"):
        if not name:continue
        try:
            face=ImageFont.truetype(name,210)
            break
        except OSError:pass
    if face is None:raise ValueError("Supply a local bold TrueType font with --font")
    glyphs=[]
    for char in text:
        if char==" ":glyphs.append((None,44));continue
        mask=Image.new("L",(280,280))
        ImageDraw.Draw(mask).text((8,8),char,font=face,fill=255,anchor="lt")
        glyph=mask.crop(mask.getbbox())
        width=43 if char in "I1" else 98
        glyphs.append((glyph.resize((width,158),Image.Resampling.LANCZOS),width))
    x=(1040-sum(width for _,width in glyphs)-22*(len(glyphs)-1))//2
    for glyph,width in glyphs:
        if glyph:image.paste((22,24,23),(x,32,x+width,190),glyph)
        x+=width+22
    return image


def prepare(car,plate,font_path=None):
    if not re.fullmatch(r"[A-Z]{2}[0-9]{2} [A-Z]{3}",plate):
        raise ValueError("Use a current-format UK registration such as AB24 CDE")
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
        plate_texture(plate,rear,font_path).save(car/texture)
        mats[mat]={"name":mat,"mapTo":mat,"class":"Material","version":1.5,"doubleSided":True,"Stages":[{"baseColorMap":"/vehicles/santafek/"+texture,"roughnessFactor":0.38}, {}, {}, {}]}
        data["parts"][slot]=mat
        parts[mat]={"information":{"name":"UK rear registration plate" if rear else "UK front registration plate"},"slotType":slot,"flexbodies":[["mesh","[group]:","nonFlexMaterials"],[mat,[group]]]}
        # Use the donor's EU plate locations. Read left to right while facing each bumper.
        y,z=(2.507,.44) if rear else (-2.304,.51)
        side=1 if rear else -1
        tilt=math.radians(11 if rear else 0)
        pts=[]
        for xx,zz in ((-.26,-.055),(.26,-.055),(.26,.055),(-.26,.055)):
            pts.extend((xx*(-side),y-math.sin(tilt)*zz,z+math.cos(tilt)*zz))
        def source(tag,values,coords):
            flat=" ".join(f"{v:.7g}" for v in values)
            params="".join(f'<param name="{a}" type="float"/>' for a in coords)
            return f'<source id="{mat}{tag}"><float_array id="{mat}{tag}A" count="{len(values)}">{flat}</float_array><technique_common><accessor source="#{mat}{tag}A" count="{len(values)//len(coords)}" stride="{len(coords)}">{params}</accessor></technique_common></source>'
        geometries.append(f'<geometry id="{mat}G"><mesh>'+source("pos",pts,"XYZ")+source("uv",[0,0,1,0,1,1,0,1],"ST")+source("norm",[0,side,0]*4,"XYZ")+f'<vertices id="{mat}V"><input semantic="POSITION" source="#{mat}pos"/></vertices><triangles count="2" material="{mat}"><input semantic="VERTEX" source="#{mat}V" offset="0"/><input semantic="NORMAL" source="#{mat}norm" offset="0"/><input semantic="TEXCOORD" source="#{mat}uv" offset="0" set="0"/><p>0 1 2 0 2 3</p></triangles></mesh></geometry>')
        scenes.append(f'<node id="{mat}" name="{mat}"><instance_geometry url="#{mat}G"><bind_material><technique_common><instance_material symbol="{mat}" target="#{mat}M"/></technique_common></bind_material></instance_geometry></node>')
        materials.append(f'<material id="{mat}M" name="{mat}"><instance_effect url="#{mat}FX"/></material>')
        effects.append(f'<effect id="{mat}FX"><profile_COMMON><technique sid="common"><lambert><diffuse><color>1 1 1 1</color></diffuse></lambert></technique></profile_COMMON></effect>')
    (car/"ukmx5_reg.dae").write_text('<?xml version="1.0"?><COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1"><asset><unit meter="1" name="meter"/><up_axis>Z_UP</up_axis></asset><library_effects>'+''.join(effects)+'</library_effects><library_materials>'+''.join(materials)+'</library_materials><library_geometries>'+''.join(geometries)+'</library_geometries><library_visual_scenes><visual_scene id="regScene">'+''.join(scenes)+'</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#regScene"/></scene></COLLADA>',encoding="utf-8")
    (car/"ukmx5_reg.materials.json").write_text(json.dumps(mats,indent=2))
    (car/"ukmx5_reg.jbeam").write_text(json.dumps(parts,indent=2))
    config.write_text(json.dumps(data,indent=2))
    meta_file=car/("info_"+PRESET+".json")
    meta=json.loads(meta_file.read_text())
    meta.pop("defaultPaintName1",None)
    meta["Description"]+=" Terracotta Orange solid finish. UK registration plates front and rear."
    meta["Years"]={"min":2024,"max":2025}
    meta_file.write_text(json.dumps(meta,indent=2))

