import subprocess, datetime as dt, os
V='/mnt/user-data/uploads/Mercado Junto/Midia/02 Gravacoes brutas/Telas 2026-12-03/'
P={ # n: (iphone start, android end-name)
 1:('18-11-05','181127'),2:('18-14-09','181436'),3:('18-15-24','181557'),4:('18-18-37','181908'),5:('18-19-45','181956'),
 7:('18-20-56','182110'),9:('18-23-21','182337'),11:('18-26-23','182819'),13:('18-44-00','184452'),14:('18-46-55','184712')}
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode().split()[0])
def info(n):
    a,b=P[n]; ip=V+f'iPhone/ScreenRecording_12-03-2026 {a}_1.mp4'; an=V+f'Android/Screen_Recording_20261203_{b}.mp4'
    s=dt.datetime.strptime(a,'%H-%M-%S'); e=dt.datetime.strptime(b,'%H%M%S')
    off=(s-(e-dt.timedelta(seconds=dur(an)))).total_seconds()
    return ip,an,off
