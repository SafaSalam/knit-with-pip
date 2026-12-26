# pixel lettering and pearls, one pixel = 3 css px
s=open('parts.py').read()
s=s.replace("(175,lh*len(lines)+(22 if name[:2]=='w_' else 14))","(118,lh*len(lines)+(15 if name[:2]=='w_' else 9))").replace("(87,(5 if","(59,(3 if").replace("else 2)+lh*i","else 1)+lh*i").replace("a/t_","c/t_").replace("a/{name}","c/{name}")
s=s.replace("text(k,v,26,26)","text(k,v,19,19)").replace("[w],39,39)","[w],28,26)").replace("['snug'],39,41)","['snug'],28,28)").replace("v>105","v>(88 if name[:2]=='w_' else 50)")
s=s[:s.index("pearl(11,'bead')")]
exec(s)
pearl(8,'ring',True);pearl(8,'bead');pearl(12,'pearl')
import colorsys
for i,(a,b,c,d) in enumerate([('#FFE3E8','#F3A0B4','#E06F8D','#B84467'),('#FFD9DA','#E2566C','#BE2844','#8C1230'),('#FFF6DC','#FBD488','#EDB04F','#C08228'),('#EFE8FF','#BBA5EE','#9378D6','#6A4FAE'),('#E4F5DF','#9FCF9C','#6FAE72','#46824C'),('#E4F0FF','#93BBF3','#5E90E0','#3A66B8')]):
    P[:]=['#FFFFFF',a,b,c,d];pearl(8,f'bead{i}')
