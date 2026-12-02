import json,sys,subprocess,urllib.parse
def search(q,dmin,dmax,n=8,extra=''):
    url="https://freesound.org/apiv2/search/text/?"+urllib.parse.urlencode({'query':q,'filter':f'license:"Creative Commons 0" duration:[{dmin} TO {dmax}]'+extra,'fields':'id,name,duration,avg_rating,num_ratings,num_downloads,username,previews','sort':'downloads_desc','page_size':n})
    r=subprocess.run(['curl','-s','--max-time','30',url],capture_output=True,text=True).stdout
    return json.loads(r).get('results',[])
if __name__=='__main__':
    for q,a,z in [("mechanical keyboard single key",0.03,0.6),("keyboard key press",0.03,0.6),("computer mouse click",0.02,0.5),("ui click",0.02,0.6),("clock tick",0.02,1.0),("bubble pop",0.03,1.0),("soft impact thud",0.1,2.5),("cinematic hit impact",0.5,4),("rubber stamp",0.1,2.0),("typing keyboard",5,120)]:
        print('==',q)
        for r in search(q,a,z,6): print(' ',r['id'],round(r['duration'],2),r['num_downloads'],round(r.get('avg_rating') or 0,1),r['username'][:12],'|',r['name'][:50])
