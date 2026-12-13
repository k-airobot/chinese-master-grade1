import re,json,sys
from pypinyin import pinyin, Style, load_phrases_dict
P=re.compile(r'[，。！？、；：“”‘’《》（）…—\s]')
NUM='一二三四五六七八九十百千万第零两'
NEUT={'爸爸':'bà ba','妈妈':'mā ma','哥哥':'gē ge','姐姐':'jiě jie','弟弟':'dì di','妹妹':'mèi mei','奶奶':'nǎi nai','爷爷':'yé ye','伯伯':'bó bo','叔叔':'shū shu','星星':'xīng xing','谢谢':'xiè xie','东西':'dōng xi','泡泡':'pào pao','月儿':'yuè ér'}
TONE4='àèìòùǜ'
load_phrases_dict({k:[[x] for x in v.split()] for k,v in NEUT.items()})
def tone(s):
    for i,g in enumerate(['āēīōūǖ','áéíóúǘ','ǎěǐǒǔǚ','àèìòùǜ']):
        if any(c in s for c in g): return i+1
    return 0
PH={'晒干':'shài gān','笼盖':'lǒng gài','泊':'bó','狐狸':'hú li','后面':'hòu mian','前面':'qián mian','外面':'wài mian','时候':'shí hou','窗户':'chuāng hu','衣服':'yī fu','朋友':'péng you','认识':'rèn shi','地方':'dì fang','庄稼':'zhuāng jia','漂亮':'piào liang','月亮':'yuè liang','记号':'jì hao','对不起':'duì bu qǐ','怕不怕':'pà bu pà','看看':'kàn kan','早上':'zǎo shang','晚上':'wǎn shang','画上':'huà shang','穿上':'chuān shang','戴上':'dài shang','轰隆隆':'hōng lōng lōng','哪儿':'nǎ r','那儿':'nà r','点儿':'diǎn r','会儿':'huì r','月儿':'yuè r','哪里':'nǎ li','那里':'nà li','三只':'sān zhī','数星':'shǔ xīng','数得':'shǔ de','都会':'dōu huì','口子':'kǒu zi','得到':'dé dào','得救':'dé jiù'}
LOCS=['井沿上','天上来','船上','身上','毛上','湖面上','架子上','树桩上','树上','笑脸上','户上','天上有','天上挂','天上只']
PH.update({'轻轻地':'qīng qīng de','曲曲地':'qū qū de','结队地':'jié duì de','洋洋地':'yáng yáng de','得意地':'dé yì de','飞快地':'fēi kuài de','着急':'zháo jí','擦着':'cā zháo','里长':'lǐ cháng','长腿':'cháng tuǐ','滴滴答答':'dī dī dā dā','两只':'liǎng zhī','干死':'gān sǐ','种了':'zhòng le','种在':'zhòng zài','眼睛':'yǎn jing','喇叭':'lǎ ba','棉花':'mián hua','风筝':'fēng zheng','铃铛':'líng dang','耳朵':'ěr duo','明白':'míng bai','道理':'dào li','欺负':'qī fu','喜欢':'xǐ huan','窟窿':'kū long','精神':'jīng shen'})
LOCS+=['街上','甲上','绸上','高山上','界上有','滩上','卡上','线上','谱上','台上','桌子上']
PH.update({'里面':'lǐ miàn','无处':'wú chù','为师':'wéi shī','没过':'méi guò','哥哥':'gē ge','弹奏':'tán zòu','老实':'lǎo shi','大觉':'dà jiào','舍不得':'shě bu de','老爷':'lǎo ye','厉害':'lì hai','怕脏':'pà zāng','鸟儿':'niǎo r','的士兵':'de shì bīng','缝的':'féng de','衣服':'yī fu'})
DIW=set('地方 地球 地上 地下 地面 地图 土地 田地 大地 天地 各地 地点 地区 地里 本地 草地 遍地 满地 落地 当地 外地 此地 地位 雪地 原地 地震 地道 平地 山地 地底 陆地 空地 地毯 地板 坐地 倒地 地洞 地铁 地主 地势 地带 境地 盆地 高地 营地 基地 墓地 地形 地理 地上的 地下的 地瓜 地址'.split())
ZHE={'着急':'zháo','睡着':'zháo','擦着':'zháo','着凉':'zháo','着迷':'zháo','着火':'zháo','着想':'zhuó','着陆':'zhuó','衣着':'zhuó','着落':'zhuó','沉着':'zhuó','着重':'zhuó'}
def fix(chars,py):
    s=''.join(chars)
    for i,c in enumerate(chars):
        prv=chars[i-1] if i else ''
        if c=='谁': py[i]='shéi'
        if c=='得' and py[i]=='dé' and s[i:i+2] not in ('得到','得救'): py[i]='de'
        if c=='地' and i+1<len(chars) and prv and prv in '颗呼冬沙兴停沉': py[i]='de'
        if c=='里' and not (prv and (prv in NUM or prv in '多千万')) and py[i]=='lǐ': py[i]='li'
    for i,c in enumerate(chars):
        prv=chars[i-1] if i else '';nxt=chars[i+1] if i+1<len(chars) else ''
        if c=='地' and py[i]=='dì' and prv and prv not in '和与了的块片在到这那' and (prv+c) not in DIW and (c+nxt) not in DIW and not s[max(0,i-2):i+1] in DIW: py[i]='de'
        if c=='着':
            w=ZHE.get(prv+c) or ZHE.get(c+nxt)
            py[i]=w if w else 'zhe'
        if c=='只' and prv and prv in '这那哪几每两一二三四五六七八九十多' and py[i]=='zhǐ': py[i]='zhī'
    for w,v in PH.items():
        st=0
        while (j:=s.find(w,st))>=0:
            for k,x in enumerate(v.split()): py[j+k]=x
            st=j+1
    for w in LOCS:
        st=0
        while (j:=s.find(w,st))>=0:
            k=j+w.index('上'); py[k]='shang'; st=j+1
WO={'晒干':'shàigān','笼盖':'lǒnggài','泊':'bó','眉毛':'méimao','应':'yìng','尽':'jìn','数':'shù','种':'zhòng','长':'zhǎng','为':'wèi','见':'xiàn','背':'bèi','系':'jì','哪儿':'nǎr','那么':'nàme','一觉':'yíjiào','觉得':'juéde','得救':'déjiù','散学':'sànxué','似':'sì','更':'gèng','的时候':'de shíhou','有时候':'yǒushíhou','古时候':'gǔshíhou','一点儿':'yìdiǎnr','一会儿':'yíhuìr','一下子':'yíxiàzi','一口气':'yìkǒuqì','一些':'yìxiē','一…就…':'yī…jiù…','一边':'yìbiān','几个':'jǐ ge','东西':'dōngxi','月亮':'yuèliang','漂亮':'piàoliang','狐狸':'húli','后面':'hòumian','窗户':'chuānghu','衣服':'yīfu','朋友':'péngyou','认识':'rènshi','庄稼':'zhuāngjia','记号':'jìhao','对不起':'duìbuqǐ','谁也':'shéi yě','稚子':'zhìzǐ','长大':'zhǎngdà','颗':'kē','头':'tóu'}
WO.update({'子':'zǐ','未还':'wèihuán','飞将':'fēijiàng','脏':'zāng','玻璃':'bōli','日长':'rìcháng','堤岸':"dī'àn",'黑暗':"hēi'àn",'嫦娥':"Cháng'é",'高傲':"gāo'ào",'翁媪':"wēng'ǎo",'木偶':"mù'ǒu",'缝':'féng','朝阳':'cháoyáng','亡赖':'wúlài','剥':'bō','盛':'chéng','降':'xiáng','单于':'chányú','将':'jiāng','拜…为师':'bài…wéi shī','不管…还是…':'bùguǎn…háishi…','分之':'fēnzhī','似':'sì','老爷':'lǎoye','厉害':'lìhai','乖':'guāi'});WO.update({'斜':'xiá','挑':'tiǎo','擦着':'cāzháo','欺负':'qīfu','没':'mò','得活':'dé huó','一天比一天':'yì tiān bǐ yì tiān','一边…一边…':'yìbiān…yìbiān…','每…就…':'měi…jiù…','只要…就…':'zhǐyào…jiù…','既…又…':'jì…yòu…','越…越…':'yuè…yuè…','从…起':'cóng…qǐ','西子':'Xīzǐ','疼爱':"téng'ài",'天鹅':"tiān'é",'两岸':"liǎng'àn",'亲爱的':"qīn'ài de",'喜欢':'xǐhuan','铃铛':'língdang','耳朵':'ěrduo','风筝':'fēngzheng','圈':'juàn','窟窿':'kūlong','得意':'déyì','棉花':'miánhua','精神':'jīngshen','喇叭':'lǎba','干死':'gānsǐ','为':'wéi','明白':'míngbai','道理':'dàoli','光着脚':'guāngzhe jiǎo','个不停':'ge bù tíng','烤鹅':"kǎo'é",'一点点':'yìdiǎndiǎn'})
# grade 5+
PH.update({'带来了':'dài lái le','高高地':'gāo gāo de','落下来':'luò xià lái','封为':'fēng wéi','为王':'wéi wáng','背着荆':'bēi zhe jīng','块石头':'kuài shí tou','万只':'wàn zhī','四更':'sì gēng','数清':'shǔ qīng','妻子说':'qī zi shuō','力气':'lì qi','少不了':'shǎo bu liǎo','人为什么':'rén wèi shén me','一场':'yì chǎng','休息':'xiū xi','亲戚':'qīn qi','热闹':'rè nao','蚂蚱':'mà zha','告诉':'gào su'})
WO.update({'识':'zhì','更':'gēng','当':'dàng','拜…为王':'bài…wéi wáng','应声':'yìngshēng','孤儿':"gū'ér",'临安':"Lín'ān",'亲戚':'qīnqi','少不了':'shǎobuliǎo','力气':'lìqi','休息':'xiūxi','聒':'guō','蚂蚱':'màzha','热闹':'rènao','越是…越…':'yuèshì…yuè…','为设':'wèi shè','告诉':'gàosu'})
# grade 6
PH.update({'得把他们':'děi bǎ tā men','丈夫':'zhàng fu','沙地':'shā dì','下面是':'xià mian shì','种着':'zhòng zhe','难弹':'nán tán','自己弹':'zì jǐ tán','弹了':'tán le','弹出':'tán chū','种庄稼':'zhòng zhuāng jia','人儿':'rén r','弟弟':'dì di','佩服':'pèi fu','姑娘':'gū niang','粮食':'liáng shi'})
WO.update({'卷地':'juǎndì','缝里':'fèng li','沙地':'shādì','丈夫':'zhàngfu','得':'děi','不安':"bù'ān",'汤汤':'shāngshāng','弹':'tán','长':'cháng','粮食':'liángshi','姑娘':'gūniang','小人儿':'xiǎorénr','白鹅':"bái'é",'柳斜':'liǔxié','佩服':'pèifu','子规':'zǐguī','无再少':'wú zài shào','朝雨':'zhāoyǔ','客舍':'kèshè','更尽':'gèng jìn','游子':'yóuzǐ','当春':'dāngchūn','雨雪':'yùxuě','鸿鹄':'hónghú','缴':'zhuó','与':'yú','多知':'duō zhì','答案':"dá'àn"})
# middle school 1
PH.update({'娃娃':'wá wa','收拾':'shōu shi','上面有':'shàng mian yǒu','树叶里':'shù yè li','凯勒':'kǎi lè','名字':'míng zi','卡在':'qiǎ zài','下面那':'xià mian nà','种到':'zhòng dào','阿长':'ā cháng','规矩':'guī ju','哥儿':'gē r','画儿':'huà r','初一':'chū yī','种蔬菜':'zhòng shū cài','还给地面':'hái gěi dì miàn'})
WO.update({'规矩':'guīju','卡':'qiǎ','哥儿':'gēr','初一':'chūyī','收拾':'shōushi'})
WO.update({'不亦说乎':'bú yì yuè hū','三省':'sān xǐng','背起':'bēiqǐ','在不':'zài fǒu','俄而':"é'ér",'夫':'fú','担':'dàn','亡':'wú','舍然':'shìrán','挑出':'tiāochū','春朝':'chūnzhāo','获得':'huòdé','傍地走':'bàng dì zǒu','葫芦':'húlu','杓':'sháo','调':'tiáo','蕃':'fán','牡丹':'mǔdan','予':'yú','简朴':'jiǎnpǔ','河干':'hégān','白日斜':'bái rì xié','报平安':"bào píng'ān",'反而':"fǎn'ér",'先生':'xiānsheng','暖和':'nuǎnhuo','柳暗花明':"liǔ'àn huāmíng",'吴下阿蒙':'Wúxià Āméng'})
PH.update({'先生':'xiān sheng','居里':'jū lǐ','获得':'huò dé','一种花':'yì zhǒng huā','证明了':'zhèng míng le','分成':'fēn chéng','种瓜':'zhòng guā','背着腰':'bēi zhe yāo','系着':'jì zhe','照片':'zhào piàn','得不到':'dé bú dào'})
WO.update({'属引':'zhǔyǐn','沾裳':'zhāncháng','与其奇':'yù qí qí','直视无碍':"zhíshì wú'ài",'空余':'kōngyú','汉塞':'hànsài','候骑':'hòujì','都护':'dūhù','已而':"yǐ'ér",'被甲':'pījiǎ','长息':'chángxī','得志':'dézhì','得道':'dédào','遗所思':'wèi suǒ sī','相与还':'xiāngyǔ huán','夹岸':"jiā'àn",'俶尔':"chù'ěr",'儵鱼':'tiáoyú','自强':'zìqiǎng','选贤与能':'xuǎn xián jǔ néng','矜寡':'guān guǎ','男有分':'nán yǒu fèn','祗辱':'zhǐ rǔ','食之':'sì zhī','出门看':'chū mén kān','子宁':'zǐ nìng','挑达':'tiāotà','诺贝尔奖':"Nuòbèi'ěr jiǎng",'扑面而来':"pūmiàn ér lái",'系向':'xìxiàng','照片':'zhàopiàn','亲戚':'qīnqī','不惠':'bú huì'})
PH.update({'于勒':'yú lè','才中了':'cái zhòng le','我中了':'wǒ zhòng le','嘴巴':'zuǐ ba','巴结':'bā jie','看不起':'kàn bu qǐ','答应':'dā ying','乡下':'xiāng xia','老太太':'lǎo tài tai','马虎':'mǎ hu','唯一':'wéi yī','首饰':'shǒu shi','划着':'huá zhe'})
WO.update({'沙鸥':"shā'ōu",'冰塞川':'bīng sè chuān','太行':'Tàiháng','长精神':'zhǎng jīngshén','嘴巴':'zuǐba','巴结':'bājie','答应':'dāying','乡下':'xiāngxia','老太太':'lǎotàitai','马虎':'mǎhu','燕然未勒':'Yānrán wèi lè','的卢':'dílú','赢得':'yíngdé','丝方尽':'sī fāng jìn','欲说还休':'yù shuō huán xiū','强说愁':'qiǎng shuō chóu','识尽':'shíjìn','首饰匠':'shǒushi jiàng','得兼':'déjiān','一箪食':'yì dān sì','呼尔':"hū'ěr",'行道之人':'xíng dào zhī rén','蹴尔':"cù'ěr",'何间':'hé jiàn','昳丽':'yìlì','鸿鹄之志':'hónghú zhī zhì','宁有种乎':'nìng yǒu zhǒng hū','流血':'liúxuè','表里':'biǎolǐ','始得归':'shǐ dé guī','乡里人':'xiānglǐ rén','阿谁':'āshuí','累累':'léiléi','一为别':'yì wéi bié','热爱':"rè'ài",'划龙舟':'huá lóngzhōu','骄傲':"jiāo'ào",'谩有':'màn yǒu','就要…了':'jiùyào…le','而已':"ér'yǐ",'舟子':'zhōuzǐ','中举':'zhòngjǔ','看不起':'kànbuqǐ','唯一':'wéiyī'})
PH.update({'看得到':'kàn de dào','听得到':'tīng de dào','颇':'pō','好地理解':'hǎo de lǐ jiě','合同':'hé tong','疟疾':'nüè ji','血泊':'xuè pō','别里科夫':'bié lǐ kē fū','格里高尔':'gé lǐ gāo ěr'})
WO.update({'跂而望':'qì ér wàng','俟我':'sì wǒ','度然后':'duó rán hòu','之畜':'zhī xù','亡郑':'wáng zhèng','秦伯说':'qín bó yuè','颇':'pō','廉颇':'liánpō','疟疾':'nüèji','合同':'hétong','血泊':'xuèpō','别里科夫':'Biélǐkēfū','格里高尔':'Gélǐgāo\'ěr','天姥':'tiānmǔ','说怿':'yuèyì','归荑':'kuìtí','还顾':'huángù','错杂弹':'cuòzátán','切切':'qièqiè','无尽藏':'wújìnzàng','还复来':'huánfùlái','莫春':'mùchūn','衣帛':'yìbó','中音':'zhòngyīn','更刀':'gēngdāo','有间':'yǒujiàn','数目':'shuòmù','塞源':'sèyuán','阿房':'ēpáng','为国者':'wéi guó zhě','重湖叠巘':'chónghúdiéyǎn','何时了':'hé shí liǎo','都会':'dūhuì','不胜簪':'bùshēngzān','济水':'jǐshuǐ','冠者':'guànzhě','心为甚':'xīn wéi shèn','噫吁嚱':'yīxūxī','桂子':'guìzǐ'})
PH.update({'活泼':'huó po','老公公':'lǎo gōng gong','讲究':'jiǎng jiu','全长':'quán cháng','最长':'zuì cháng','公里':'gōng lǐ','称为':'chēng wéi','冤枉':'yuān wang','聪明':'cōng ming','塞万提斯':'sài wàn tí sī'})
WO.update({'众星共之':'zhòng xīng gǒng zhī','是知也':'shì zhì yě','子贡':'Zǐgòng','孺子':'rúzǐ','所恶':'suǒwù','几于道':'jī yú dào','累土':'lěitǔ','且夫':'qiěfú','抢榆枋':'qiāng yú fāng','控于地':'kòng yú dì','小知':'xiǎozhì','兼爱':"jiān'ài",'兼相爱':"jiān xiāng'ài",'交相恶':'jiāo xiāng wù','蜀相':'Shǔxiàng','不称意':'bú chènyì','明朝':'míngzhāo','那堪':'nǎkān','蛾儿':"é'ér",'思量':'sīliang','泪千行':'lèi qiān háng','那知':'nǎzhī','千载':'qiānzǎi','讲究':'jiǎngjiu','全长':'quáncháng','公里':'gōnglǐ','会稽':'Kuàijī','悲夫':'bēifú','被发':'pīfà','降之':'xiángzhī','揭竿为旗':'jiē gān wéi qí','景从':'yǐngcóng','作难':'zuònàn','气息奄奄':'qìxī yǎnyǎn','项脊轩':'Xiàngjǐxuān','知还':'zhīhuán','病偻':'bìnglǚ','彭蠡':'Pénglǐ','以为裳':'yǐ wéi cháng','解鞍':"jiě'ān",'薄似纱':'bó sì shā','罗裳':'luócháng','冤枉':'yuānwang','聪明':'cōngming','塞万提斯':'Sàiwàntísī','活泼':'huópo','老公公':'lǎogōnggong','柔情似水':'róuqíng sì shuǐ','达尔文':"Dá'ěrwén",'暮霭':"mù'ǎi",'群鸥':"qún'ōu",'和而不同':"hé'ér bù tóng"})
PH.update({'圣地亚哥':'shèng dì yà gē','东西方':'dōng xī fāng','核桃':'hé tao','之一至今':'zhī yī zhì jīn'})
WO.update({'数罟':'cùgǔ','尽吾志':'jìn wú zhì','养生丧死':'yǎngshēng sāngsǐ','于嗟':'xūjiē','徂尔':"cú'ěr",'被犀甲':'pī xī jiǎ','何所似':'hé suǒ sì','省识':'xǐngshí','曲中论':'qǔ zhōng lùn','更著':'gèng zhuó','生查子':'Shēngzhāzǐ','黄花地':'huáng huā dì','圣地亚哥':'Shèngdìyàgē','核桃':'hétao','巴尔扎克':"Bā'ěrzhākè",'长戚戚':'cháng qīqī','民为贵':'mín wéi guì','君为轻':'jūn wéi qīng','尽信书':'jìn xìn shū','应之以治':'yìng zhī yǐ zhì','自度其足':'zì duó qí zú','宁信度':'nìng xìn dù','母欺子':'mǔ qī zǐ','为质':'wéi zhì','强谏':'qiǎngjiàn','百乘':'bǎishèng','遗赵王书':'wèi Zhào wáng shū','经宿':'jīngxiǔ','兴尽':'xìng jìn','人一能之':'rén yī néng zhī','中节':'zhòngjié','辰宿':'chénxiù','露结为霜':'lù jié wéi shuāng','秋兴':'qiūxìng','接地阴':'jiē dì yīn','天长地久':'tiānchángdìjiǔ','降幡':'xiángfān','出石头':'chū Shítóu','燕脂':'yānzhī','台上玩月':'tái shàng wán yuè','为欢几何':'wéi huān jǐ hé','不应':'bú yìng','塞苍冥':'sè cāng míng','节乃见':'jié nǎi xiàn','婴儿':"yīng'ér",'喜爱':"xǐ'ài",'长安君':"Cháng'ānjūn",'戴安道':'Dài Āndào','欧也妮':'Ōuyěnī','车儿':'chēr'})
def auto(text):
    chars=[c for c in text if not P.match(c)]
    s=''.join(chars)
    py=[x[0] for x in pinyin(s,style=Style.TONE)]
    # 一 / 不 sandhi
    for i,c in enumerate(chars):
        nxt=chars[i+1] if i+1<len(chars) else ''
        prv=chars[i-1] if i>0 else ''
        if c=='一':
            if prv and nxt and prv==nxt and prv not in NUM and (i<2 or chars[i-2]!='一'): py[i]='yi'
            elif (prv and prv in NUM) or (nxt in NUM and nxt not in '百千万') or not nxt or s[i+1:i+3]=='年级' or prv=='第': py[i]='yī'
            elif tone(py[i+1])==4 or py[i+1] in ('ge',): py[i]='yí'
            else: py[i]='yì'
        if c=='不' and nxt and tone(py[i+1])==4 and py[i]=='bù': py[i]='bú'
    fix(chars,py)
    return ' '.join(py)
src=open(sys.argv[1],encoding='utf-8').read().splitlines()
stages=[];cur=None
for ln in src:
    if not ln or ln.startswith('#'): continue
    k=ln[0]; rest=ln[1:] if k=='@' else ln[2:]
    if k=='S': stages.append({'stage':rest,'units':[]})
    elif k=='U': stages[-1]['units'].append({'name':rest,'lessons':[]})
    elif k=='@':
        f=rest.split('|'); cur=[f[0],f[1],f[2],f[3] if len(f)>3 else '',[],[],[]]; stages[-1]['units'][-1]['lessons'].append(cur)
    elif k=='L':
        f=rest.split('|'); py=f[2] if len(f)>2 else auto(f[0]); cur[4].append([f[0],py,f[1]])
    elif k=='W':
        f=rest.split('='); w=f[0]; py=WO.get(w) or auto(w).replace(' ',''); cur[5].append('='.join([w,py,f[1]]+([f[2]] if len(f)>2 else [])))
    elif k=='G':
        f=rest.split('|',1); cur[6].append(f)
for st in stages:
    for u in st['units']:
        for l in u['lessons']: l[5]=';'.join(l[5])
json.dump(stages,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False)
# review listing
for st in stages:
  for u in st['units']:
    for l in u['lessons']:
      for z,p,k in l[4]: print(l[0],z,'|',p)
      print(l[0],'W:',l[5])
