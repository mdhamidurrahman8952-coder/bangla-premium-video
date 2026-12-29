// Every story object once, vertical. Times belong to this test video: take the patterns, not the words.
hook({small:'ক্লায়েন্ট হান্টিং নিয়ে', big:'সমস্যা?'});
scene(1,'light',{transition:'circle',wall:'দোকান'},p=>{text(p,{x:540,y:250,w:960,align:'center'},[['sm',76,'দোকানটা@1.1'],['big red',170,'বন্ধ@1.5 হলো@1.6']]);shop(p,160,560,760,{at:1.1,close:1.8,name:'আমার দোকান'})});
scene(3.4,'dark',{},p=>{text(p,{x:540,y:300,w:960,align:'center'},[['big',170,'আবার@3.5 খুললো@3.6']]);shop(p,160,620,760,{at:3.45,open:4.0})});
scene(5.0,'light',{},p=>{text(p,{x:540,y:300,w:960,align:'center'},[['big',150,'বড়@5.1 খবর@5.2']]);news(p,90,560,900,820,{at:5.2,head:'সবাই|শিখছে',stamp:'সত্যি',stampAt:5.8,color:'green'})});
scene(6.95,'dark',{wall:'সফল'},p=>{text(p,{x:540,y:330,w:960,align:'center'},[['big alt',190,'সবার@7.1 উপরে@7.3']]);peak(p,{at:7,climb:7.4,flag:8.5,h:1350})});
scene(9.66,'light',{},p=>{text(p,{x:540,y:300,w:960,align:'center'},[['big red',160,'চার্জ@9.8 শেষ@10']]);battery(p,170,560,660,{at:10.1,from:90,to:9});people(p,120,1020,840,{n:16,cols:8,at:10,dur:.8,leave:11.3})});
scene(12.05,'dark',{},p=>{text(p,{x:540,y:300,w:960,align:'center'},[['big',170,'তালা@12.2 খুললো@12.7']]);lock(p,240,580,600,12.2,{open:12.8})});
scene(13.52,'light',{},p=>{text(p,{x:540,y:300,w:960,align:'center'},[['big',150,'কোনটা@13.6 ভারী@13.8']]);balance(p,60,600,960,{at:13.6,tip:14.4,left:['clock','সময়'],right:['banknote','টাকা'],heavy:'right'})});
scene(17.48,'light',{wall:{text:'প্রমাণ',k:1.3}},p=>{text(p,{x:540,y:260,w:960,align:'center'},[['big',150,'প্রমাণ@17.6 কোথায়@17.8']]);paper(p,210,500,660,860,{at:17.6,title:'রিপোর্ট',search:[18,18.9],stamp:'পাওয়া যায়নি',stampAt:19})});
scene(19.77,'dark',{bg:'bokeh'},p=>{text(p,{x:540,y:300,w:960,align:'center'},[['big alt',170,'নতুন@19.9 সুযোগ@20.1']]);door(p,330,560,740,{at:19.9,open:20.5,label:'শুরু'})});
scene(21.62,'light',{},p=>{text(p,{x:540,y:300,w:960,align:'center'},[['big',170,'অনুমোদন@21.7']]);stamp(p,190,620,700,'অনুমোদিত',22.2,{color:'green'})});
