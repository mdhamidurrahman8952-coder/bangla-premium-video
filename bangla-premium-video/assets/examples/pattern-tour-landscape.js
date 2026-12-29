// Pattern tour, landscape 1920x1080. Copy the pattern, never the words or the times.
scene(0,'video',{side:'right',clean:true},p=>{stack(p,p.area,{small:'এবার@36.95 একটু@37',big:'ভাবুন@37.1 তো@37.2',style:'~letters'})});
scene(38.15,'light',{},p=>{focus(p,[['leaf','অর্গানিক@38.3',38.2,'check'],['trees','আফ্রিকার@38.8 জঙ্গল@39',38.8,'check'],['droplet','মধু@39.3',39.3,'check']],{all:39.8,result:{at:40.1,lines:[['big',90,'জংলি@40.2 মধু@40.4']]}})});
scene(41.95,'dark',{},p=>{stack(p,{x:110,y:250,w:800},{small:'সারা',big:'বিশ্বে@42.2'});worldmap(p,250,160,1560,[['আমেরিকা',43.0],['যুক্তরাজ্য',43.4],['অস্ট্রেলিয়া',43.8]],{from:'বাংলাদেশ'})});
scene(45.383,'light',{},p=>{versus(p,110,130,1700,800,['আগে@45.5','frown',['কপি-পেস্ট@45.8','রিপ্লাই নেই@46']],['এখন@46.4','smile',['কাস্টম অফার@46.8','[Fiverr] রিপ্লাই@47']],45.5)});
scene(48,'hero',{side:'left'},p=>{counter(p,p.area,0,125000,48.2,{pre:'৳',size:230});gauge(p,130,700,300,94,48.6,'ছাড়')});
scene(50.36,'light',{bg:'bokeh'},p=>{band(p,440,260,50.4);['bulb','clipboard','cash','trophy','gift'].forEach((n,i)=>prop(p,n,60+i*365,380,340,50.5+i*.1))});
scene(52.4,'light',{},p=>{['target','bell','hourglass','megaphone','calendar','box','coin','tile:rocket'].forEach((n,i)=>prop(p,n,80+(i%4)*450,60+Math.floor(i/4)*500,400,52.5+i*.05))});
scene(53.92,'dark',{},p=>{phonevideo(p,1250,90,900,54);stack(p,p.area,{tag:'লাইভ@54',small:'সরাসরি@54.1',big:'ক্লাস@54.3',tail:'করবেন@54.5'})});
scene(56,'light',{},p=>{const a=split(p,56,{arrow:56.6});stack(p,a,{small:'বিদেশি@56.24',big:'ক্লায়েন্ট@56.7'})});
scene(58.2,'behind',{side:'left',transition:'leak'},p=>{stack(p,p.area,{big:'সিস্টেমটা@58.9',small:'শিখে@58.5',tail:'নিবেন@59.4',style:'glow'})});
scene(59.967,'light',{},p=>{card(p,110,240,1700,640);sun(p,1380,560,270,60.1);cutout(p,1040,120,700,760,60);text(p,{x:200,y:560,w:760},[['sm',70,'আমরা@60.2'],['big outline',150,'আপনার@60.4'],['big ~wipe',150,'নাম@60.6']])});
