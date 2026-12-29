// Pattern tour, vertical 1080x1920: one scene for each layout. Copy the pattern, never the words or the times.
scene(0,'behind',{},p=>{const c=stack(p,p.area,{small:'জি@1.08',big:'ওস্তাদ@1.27',tail:'কিছু@1.62 বলেন@1.85'});selectbox(c.children[1],2)});
scene(2.75,'light',{},p=>{const a=split(p,2.8,{arrow:3.6});stack(p,a,{small:'আপনি@2.86 কি@3.12',big:'ক্লায়েন্ট@3.32|হান্টিং@3.62',tail:'নিয়ে@3.95'})});
scene(5.0,'light',{},p=>{focus(p,[['badge-dollar-sign','সমস্যা@5.3',5.05,'x',5.6],['handshake','ফেস@5.7 করতেছেন@5.92',5.7,'check',6.0]],{all:6.1,result:{at:6.25,lines:[['big',130,'না?@6.3']]}})});
scene(6.95,'dark',{bg:'bokeh'},p=>{stack(p,p.area,{small:'তাহলে@7.05 আমাদের@7.42',big:'ওয়েবিনারে@7.75'});prop(p,'rocket',300,700,480,7.3)});
scene(8.2,'light',{transition:'ring'},p=>{orbit(p,240,230,600,8.25);tiles(p,60,960,300,340,30,[['leaf','অর্গানিক@8.5','',8.4],['globe','রাশিয়া@8.8','',8.7],['map-pin','ঢাকা@9.0','',9]]);text(p,{x:540,y:1390,w:900,align:'center'},[['sm',72,'এখনই@9.1 জয়েন@9.2']])});
scene(9.66,'video',{side:'bottom'},p=>{const c=stack(p,p.area,{tag:'আপনার@9.74',big:'সমস্যা@10.25',tail:'সলভ@10.62'});circle(c.children[1],10.5)});
scene(11.0,'light',{},p=>{text(p,{x:110,y:330,w:860},[['big solid',150,'আস্তে@11.05 আস্তে@11.1'],['big mark',110,'বাড়বে@11.3']],24);pile(p,70,620,940,760,[1,2,3,4],'trophy',11.0,{label:'নিজেকে@11.2',fast:.05})});
scene(12.15,'dark',{},p=>{stack(p,p.area,{small:'সারা@12.2',big:'বাংলাদেশে@12.4'});bdmap(p,200,520,900,[['ঢাকা',12.7],['সিলেট',12.9],['খুলনা',13.1]])});
scene(13.5,'light',{},p=>{card(p,60,560,960,800);sun(p,760,860,230,13.6);cutout(p,430,400,600,960,13.55);stack(p,{x:120,y:900,w:400},{small:'আমাদের@13.65',big:'নিচে@13.9',tail:'দেওয়া@14.1'})});
scene(14.35,'light',{bg:'grid'},p=>{notes(p,120,620,840,[['notebook-pen','খাতা-কলম@14.65',14.6],['app-window','নোশনের@14.75 মধ্যে@14.8',14.75],['file-plus','একটা@14.9 পেইজ@14.95',14.9]])});
scene(17.48,'behind',{transition:'leak'},p=>{const c=stack(p,p.area,{small:'বুক@17.62',big:'নাউ@17.84',style:'~skew'});confetti(p,18)});
scene(18.95,'light',{},p=>{timeline(p,110,560,860,[['বুক@19.03 {করে}@19.2',19.0],['ফেলুন@19.4',19.4],['এরপর@19.8|আপনি@19.95',19.75,'shopping-cart',1]])});
scene(20.15,'light',{},p=>{card(p,60,200,960,1000);stack(p,{x:120,y:420,w:840},{small:'হোয়াটসঅ্যাপ@20.2',big:'লিংকের@20.5'});laptop(p,130,720,820,20.2,{live:1})});
scene(21.65,'light',{},p=>{card(p,60,440,960,760);sun(p,740,800,220,21.7);image(p,'jar.png',580,480,340,21.8);text(p,{x:120,y:800,w:440},[['sm',64,'সেই@21.7'],['big',130,'ক্লিক@22.15'],['big',130,'করবেন@22.4']])});
scene(22.93,'video',{side:'bottom',transition:'diagonal'},p=>{viewfinder(p,140,1080,800,470,23);const c=stack(p,p.area,{small:'তাহলে@22.96 আমাদের@23.14',big:'গ্রুপে@23.62',style:'~letters'});underline(c.children[1],23.8)});
