lines=["I was the last human on Earth.","For three years, the only voice I heard was mine.","Then somebody rang my doorbell.","Who's there?","Two quick knocks. Then one.","I checked the hallway camera.","Wait. Look at his sleeve.","Those two strips of yellow tape?","I put those on my jacket this morning.","Would you open that door?","I did.","Nobody.","I stepped out for just a second.","My key was inside.","So I rang the bell."]
def stamp(t):
 return '00:00:%02d,%03d'%(int(t),round((t-int(t))*1000))
items=list(zip([.45,3.13,9.3,12,14.91,17.03,21.88,24.15,26.95,31.24,35.24,40,42,45.47,48.11,53.46],[2.57,6.74,11.49,13.1,16.83,18.9,23.56,26.5,29.7,32.97,36.37,41.36,44.25,47.34,49.68,54.94],lines+[lines[3]]))
items+=[(8,9.25,'[Doorbell rings]'),(13.16,14.81,'[Two quick knocks, then one]'),(44.42,45.42,'[Door slams]'),(49.96,52.1,'[Doorbell rings]'),(55.93,57.82,'[Two quick knocks, then one]')]
with open('en.srt','w') as f:
 for j,(a,b,c) in enumerate(sorted(items)):print(j+1,stamp(a)+' --> '+stamp(b),c,'',sep='\n',file=f)
