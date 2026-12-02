import json,subprocess,os,time
IDS={ # id: (group, label)
378085:('key','mech-hard'),378084:('key','mech-med'),378083:('key','mech-soft'),570754:('key','kb-press'),766639:('key','tactile-8'),766640:('key','tactile-9'),194799:('key','kb5'),564507:('key','single-stroke'),
429721:('tick','tic-alt'),422642:('tick','clock-tick'),534094:('tick','clock-tick-01'),
253168:('click','ui-button'),687105:('click','mouse-fast'),710039:('click','mouse-vlog'),445972:('click','cursor-sfx'),
221091:('pop','cartoon-pop'),401542:('pop','pop-sound'),506546:('pop','pop-01'),506545:('pop','pop-02'),
653910:('thud','soft-hit'),336495:('thud','low-hit'),336494:('thud','low-thump'),
736849:('hit','bright-hit'),736851:('hit','one-hit'),428073:('hit','sub-drop'),
470710:('stamp','traditional-stamp'),683031:('stamp','thump'),
380135:('typing','long-typing'),
}
meta={}
for id,(g,l) in IDS.items():
    m=json.loads(subprocess.run(['curl','-s','--max-time','30',f'https://freesound.org/apiv2/sounds/{id}/?fields=name,username,license,url,previews,duration'],capture_output=True,text=True).stdout)
    meta[id]=dict(group=g,label=l,name=m['name'],user=m['username'],license=m['license'],url=m['url'],dur=m['duration'])
    out=f'raw/{id}.ogg'
    subprocess.run(['curl','-s','--max-time','60','-o',out,m['previews']['preview-hq-ogg']])
    time.sleep(0.3)
    print(id,g,l,os.path.getsize(out))
json.dump(meta,open('lib_meta.json','w'),indent=1)
