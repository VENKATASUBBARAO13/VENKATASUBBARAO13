from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import math, random
P=Path(__file__).resolve().parents[1] / 'assets'
P.mkdir(parents=True,exist_ok=True)
F=Path(__file__).resolve().parent / 'fonts'
def font(n=20,b=False,mono=False):
    fn=f'{F}/dm-mono/DMMono_400Regular.ttf' if mono else f'{F}/space-grotesk/SpaceGrotesk_{700 if b else 400}{"Bold" if b else "Regular"}.ttf'
    return ImageFont.truetype(fn,n)
NAVY=(7,14,27); INK='#e9f4ff'; MUT='#9aafc7'; CYAN='#4ce9ef'; AWS='#ffb552'; GCP='#83acef'; AZURE='#53c1ff'; PURPLE='#bb9cff'; GREEN='#66e5ac'
def bg(w,h,accent=(30,75,92),grid=True):
    im=Image.new('RGB',(w,h))
    pix=im.load()
    for y in range(h):
        for x in range(w):
            z=math.exp(-(((x-w*.77)/(w*.68))**2+((y-h*.18)/(h*.85))**2)*2)
            pix[x,y]=tuple(round(NAVY[i]+accent[i]*z*.42) for i in range(3))
    d=ImageDraw.Draw(im)
    if grid:
        for x in range(16,w,44):d.line((x,0,x,h),fill='#152538',width=1)
        for y in range(16,h,44):d.line((0,y,w,y),fill='#152538',width=1)
    return im
def t(d,xy,s,n=20,c=INK,b=False,m=False,anchor=None):
    d.text(xy,s,font=font(n,b,m),fill=c,anchor=anchor)
def lines(d,x,y,items,n=22,c=MUT,step=30,b=False):
    for i,item in enumerate(items):t(d,(x,y+i*step),item,n,c,b)
def rounded(d,box,fill='#111f32',outline='#29435a',r=17,w=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def pill(d,x,y,s,color,n=17):
    w=int(d.textlength(s,font=font(n,True)))+24
    rounded(d,(x,y,x+w,y+31),fill='#13283b',outline=color,r=15)
    t(d,(x+12,y+5),s,n,color,True)
    return w
def dot(d,x,y,c,r=4):
    d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def glow(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=2)
def border(d,w,h):
    d.rounded_rectangle((1,1,w-2,h-2),radius=24,outline='#294861',width=2)
def node(d,x,y,label,sub,color,w=136):
    rounded(d,(x-w//2,y-36,x+w//2,y+36),'#0b1929',color,13,2)
    dot(d,x-w//2+13,y-20,color,3)
    t(d,(x,y-6),label,24,color,True,anchor='mm')
    t(d,(x,y+20),sub,13,MUT,m=True,anchor='mm')
# Hero animated packet flow, fixed nodes and stable labels.
w,h=1200,550
base=bg(w,h,(20,66,115))
d=ImageDraw.Draw(base)
border(d,w,h)
d.line((40,63,1160,63),fill='#36566e',width=1)
dot(d,46,34,CYAN,5); t(d,(62,22),'CLOUD MISSION CONTROL',20,CYAN,True,True)
t(d,(1158,34),'@VENKATASUBBARAO13',17,MUT,m=True,anchor='rm')
t(d,(46,105),'Hi, I’m',25,MUT)
t(d,(44,144),'Venkata',66,INK,True)
t(d,(44,213),'Subbarao',66,INK,True)
t(d,(48,300),'Aspiring Cloud & DevOps Engineer',28,CYAN,True)
t(d,(48,343),'B.Tech CSE  ·  2026 graduate',23,MUT)
t(d,(48,379),'Infrastructure  /  Automation  /  Reliability',21,MUT)
rounded(d,(46,430,484,480),'#12312e','#287c69',15)
dot(d,64,455,GREEN,5)
t(d,(79,455),'OPEN TO ENTRY-LEVEL OPPORTUNITIES',17,GREEN,True,True,anchor='lm')
# architecture radar with three cloud stations, centered terraform
cx,cy=902,279
for rr in [106,147,190]:
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline='#27455a',width=1)
# Paths between actual platform nodes and IaC center
paths=[[(902,279),(902,152)],[(902,279),(732,379)],[(902,279),(1072,379)]]
for path,c in zip(paths,[AWS,GCP,AZURE]):
    d.line(path,fill=c,width=2)
for a in range(0,360,30):
    r=188;x=cx+math.cos(math.radians(a))*r;y=cy+math.sin(math.radians(a))*r
    dot(d,x,y,'#51758a',2)
node(d,902,147,'AWS','PRIMARY',AWS,164)
node(d,732,388,'GCP','PROJECTS + LABS',GCP,170)
node(d,1072,388,'AZURE','HANDS-ON LABS',AZURE,170)
# center shield/cube glyph
d.ellipse((cx-62,cy-62,cx+62,cy+62),fill='#102b43',outline=CYAN,width=3)
d.ellipse((cx-53,cy-53,cx+53,cy+53),outline='#36788d',width=1)
t(d,(cx,cy-12),'IaC',38,CYAN,True,anchor='mm')
t(d,(cx,cy+24),'TERRAFORM',13,MUT,True,True,anchor='mm')
t(d,(902,492),'ONE ENGINEERING TOOLCHAIN',15,CYAN,True,True,anchor='mm')
# animate highlighted packets staying outside nodes
frames=[]
for i in range(40):
    im=base.copy(); g=ImageDraw.Draw(im)
    for j,(path,c) in enumerate(zip(paths,[AWS,GCP,AZURE])):
        f=(i/40+j*.29)%1
        f=(.51+f*.22) if j==0 else (.32+f*.43)
        x=path[0][0]+(path[1][0]-path[0][0])*f
        y=path[0][1]+(path[1][1]-path[0][1])*f
        glow(g,x,y,9,c);dot(g,x,y,'#f3ffff',4)
    # radar pulses in a narrow arc away from text
    a=(i*9)%360
    g.arc((cx-82,cy-82,cx+82,cy+82),a,a+29,fill=CYAN,width=3)
    frames.append(im)
frames[0].save(P/'hero-preview.png',optimize=True)
frames[0].save(P/'cloud-mission-control.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=True,disposal=2)
# Project cards with readable native diagrams.
projects=[
('foodrush','AWS · DEVOPS',AWS,'FoodRush',['Three-tier deployment automation','Quality gates, CI/CD & monitoring'],['Terraform','ECR / CI','EC2 / RDS'],['Terraform','GitHub Actions','Docker','SonarQube']),
('eks','AWS · KUBERNETES',PURPLE,'EKS Microservices',['E-commerce microservices','GitOps delivery & observability'],['GitHub Actions','Argo CD','EKS'],['Terraform','Docker','Argo CD','Grafana']),
('playvault','GOOGLE CLOUD · FULL STACK',GCP,'PlayVault',['Scalable full-stack cloud deployment','Regional load balancing & autoscaling'],['Load balancer','MIG','Flask / DB'],['Compute Engine','VPC','NGINX','MySQL']),
('cloudcart','AWS · SERVERLESS',AWS,'CloudCart',['Serverless shopping application','Private hosting & automated APIs'],['API Gateway','Lambda','DynamoDB'],['CloudFront','S3','Lambda','WAF']),
('terraform','AWS · INFRASTRUCTURE',PURPLE,'Modular AWS IaC',['Reusable three-tier infrastructure','Network, compute & database modules'],['VPC','ALB / ASG','RDS'],['Terraform','EC2','VPC','RDS']),
('monitoring','AWS · OBSERVABILITY',GREEN,'EC2 Monitoring',['Infrastructure metrics and dashboards','Alerting & incident testing'],['EC2','Prometheus','Grafana'],['CloudWatch','Grafana','PagerDuty','Prometheus']),
('aks','AZURE · KUBERNETES LAB',AZURE,'AKS with Terraform',['Azure Kubernetes Service lab','Virtual network and sample deployment'],['Terraform','AKS','K8s App'],['VNet','Azure CLI','AKS','Terraform']),
('gke','GCP · KUBERNETES LAB',GCP,'GKE with Terraform',['Private worker node infrastructure','Cloud NAT and sample deployment'],['Terraform','GKE','K8s App'],['Cloud NAT','Artifact Registry','GKE'])
]
for fn,category,col,title,desc,flow,tags in projects:
    w,h=600,340
    im=bg(w,h,(19,44,69),False); d=ImageDraw.Draw(im);border(d,w,h)
    d.rounded_rectangle((19,19,26,321),radius=4,fill=col)
    t(d,(43,26),category,16,col,True,True)
    t(d,(43,57),title,36,INK,True)
    lines(d,44,108,desc,21,MUT,29)
    # mini flow, 3 full labels
    y=201; boxes=[(43,164),(218,339),(393,554)]
    for k,(x1,x2) in enumerate(boxes):
        rounded(d,(x1,y,x2,y+55),'#0d1d30','#38576c',10)
        t(d,((x1+x2)//2,y+27),flow[k],16,col,True,anchor='mm')
        if k<2:
            xx=x2+9
            d.line((xx,y+27,boxes[k+1][0]-9,y+27),fill='#62839a',width=2)
            d.polygon([(boxes[k+1][0]-9,y+27),(boxes[k+1][0]-16,y+22),(boxes[k+1][0]-16,y+32)],fill=col)
    # compact chips on bottom, dynamic
    x=43
    for tag in tags:
        x+=pill(d,x,284,tag,col,15)+7
    im.save(P/f'project-{fn}.png',optimize=True)
# Single cloud matrix image: three distinct panels, strong headings
w,h=1200,442
im=bg(w,h,(17,56,87),False);d=ImageDraw.Draw(im);border(d,w,h)
t(d,(34,26),'MULTI-CLOUD FIELD GUIDE',20,CYAN,True,True)
t(d,(34,61),'Cloud platforms I work with',35,INK,True)
providers=[('AWS','PRIMARY FOCUS',AWS,['EC2 · VPC · ALB · ASG','IAM · S3 · RDS · ECR','EKS · Lambda · API Gateway','DynamoDB · CloudFront','WAF · CloudWatch · SSM']),
('GOOGLE CLOUD','PROJECTS + LABS',GCP,['Compute Engine · VPC','MIG · Cloud Load Balancing','Cloud NAT · Cloud Router','GKE · Cloud Storage','Cloud Run · IAM · Artifact Registry']),
('AZURE','HANDS-ON LABS',AZURE,['Virtual Machines · VNet','NSG · VM Scale Sets','Application Gateway · AKS','App Service · Azure Functions','Azure CLI · Terraform'])]
for j,(name,status,col,items) in enumerate(providers):
    x=33+j*389
    rounded(d,(x,115,x+365,405),'#101e31','#2b4660',16)
    d.line((x+18,131,x+347,131),fill=col,width=3)
    t(d,(x+21,149),name,30,col,True)
    t(d,(x+21,190),status,15,MUT,True,True)
    lines(d,x+21,228,items,20,INK,31)
im.save(P/'cloud-platforms.png',optimize=True)
# Toolchain dashboard.
w,h=1200,360
im=bg(w,h,(18,53,69),False);d=ImageDraw.Draw(im);border(d,w,h)
t(d,(35,24),'ENGINEERING TOOLCHAIN',19,CYAN,True,True)
t(d,(35,54),'From infrastructure to operations',33,INK,True)
toolgroups=[('01','PROVISION',CYAN,['Terraform','AWS / GCP / Azure','Linux · Bash · Git']),
('02','BUILD & DELIVER',PURPLE,['GitHub Actions · Jenkins','Maven · SonarQube','Argo CD']),
('03','RUN & SCALE',GCP,['Docker · Compose','Kubernetes · NGINX','Python · MySQL']),
('04','OBSERVE',GREEN,['Prometheus · Grafana','CloudWatch','Node Exporter · PagerDuty'])]
for i,(n,name,c,items) in enumerate(toolgroups):
    x=33+i*292
    rounded(d,(x,112,x+272,319),'#101d2f','#365167',14)
    t(d,(x+17,129),n,18,c,True,True)
    t(d,(x+17,161),name,23,c,True)
    lines(d,x+17,204,items,19,INK,29)
im.save(P/'toolchain.png',optimize=True)
