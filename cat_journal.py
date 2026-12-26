"""Short, offline cat stories. The owner's prose is never a story prompt."""
from datetime import date, timedelta
import json
import random

from adventure import BOSSES, CARDS, ITEMS


# Every tale has its own setup and punchline. Places and supporting characters
# can change without changing the meaning of the joke.
LANDMARKS = (
    '鱼骨', '枫糖', '蜜桃', '半月', '棉花糖', '海盐', '风铃', '胡须', '蒲公英',
    '红豆', '松果', '星屑', '铃兰', '云朵', '银杏', '青柠', '紫藤', '雪团',
    '琥珀', '珊瑚', '樱桃', '薄荷', '毛线', '贝壳', '南瓜', '珍珠', '夕照',
    '琉璃', '水晶', '泡泡', '蘑菇', '晨雾', '椰奶', '橘子', '月桂', '灯笼',
)
PLACES = ('镇', '村', '岛', '湾', '港', '谷', '城', '堡', '山庄', '集市', '街',
          '渡口', '驿站', '庄园', '小巷', '码头', '广场', '小径', '花园', '营地')
NEIGHBORS = ('松鼠', '刺猬', '浣熊', '小熊', '兔子', '狐狸', '水獭', '小鹿',
             '小狸猫', '獾先生', '熊猫', '花栗鼠', '小羊', '小猴', '田鼠')

STORIES = {
    'trip': (
        ('我在{place}应聘守门员。', '门一开，我就跑出去了。明天试试当探险家。', '看了一下午的门，我终于把门看烦了。它自己打开了！'),
        ('去{place}的路费是一个拥抱。', '我来回坐了好几趟，司机{pal}说要下班了。', '我把回程票藏在袖口，等回家就兑给你。'),
        ('我在{place}发现一条秘密通道。', '进去是衣柜，出来时我多穿了一只袜子。', '我顺着猫毛做的路标，一路爬回自己的被窝。'),
        ('我把{place}的藏宝图摊平，趴上去暖了一会儿。', '醒来发现宝藏画在我肚皮上。', '地图上多了两座山，仔细一瞧，是耳朵的影子。'),
        ('我替{place}的{pal}照看一朵云。', '它哭了两滴，我只好给它看我翻跟头。', '我去倒杯水的工夫，它和天边那群棉花糖混在了一起。'),
        ('{place}有扇门，要说出最爱的人才开。', '我把鼻子贴上去，轻轻叫了你一声。', '我连说了三遍你的名字，第三次门替我叫了声喵。'),
        ('我在{place}学会了隐身术。', '直到{pal}问我，半空中那条尾巴卖不卖。', '我以为躲得天衣无缝，肚子却抢先报了位置。'),
        ('{place}的风把我吹成了一只刺猬。', '我花了半个下午，把自己舔回原来的品种。', '{pal}举着苹果向我跑来，想试试能不能挂在我背上。'),
        ('我和{pal}在{place}交换了午饭。', '我给它看了空碗，它也给我看了空碗。知己！', '它得到小鱼，我得到一只全新的纸袋。赚啦！'),
        ('我在{place}学骑扫帚。', '刚飞出三步，就忍不住转身去抓后面的毛毛。', '它带我绕着屋子飞了三圈，地也顺便扫完了。'),
        ('在{place}抓到一颗流星！', '我许愿再来一颗。第二颗是留给你的。', '它说还赶着去实现别人的愿望，我赶紧把爪子松开。'),
        ('{place}的{pal}给我画了肖像。', '我提了一点小意见，它把鱼干画得比我还大。', '它让我保持微笑。等它画完，我的胡子也跟着翘了半天。'),
        ('我在{place}立了块路牌，箭头指向家的方向。', '看久了有点想你，就跟着走了。', '一群小鸭子跟着我走。今晚能不能加几个碗？'),
        ('{place}有家店专卖寂静。', '我挑了最安静的一罐，付钱时不小心打了个呼噜。', '老板说我一进门，架上的货就全被我的铃声吓跑了。'),
        ('我在{place}第一次当船长。', '船员有左爪、右爪，还有一条坚持要下船的尾巴。', '出发前我偷偷尝了尝海水。难怪鱼自带咸味。'),
        ('我到{place}帮{pal}测量地毯。', '长度是四只我，宽度是两只伸懒腰的我。', '每量完一段就打个滚，量到天黑我只记得它好软。'),
        ('我去{place}找传说中的巨龙。', '它在打嗝，每打一声，就有一锅爆米花出炉。', '它拜我为师，想学学怎样把火气变成呼噜声。'),
        ('我在{place}买了一支会说话的笔。', '它把我的日记念给我听，整整三页喵。', '每当我想写「再吃一口」，它就大声提醒我这是第几口。'),
        ('我想从{place}寄个拥抱给你。', '邮差说超重了，我就自己带回来了。', '信封刚好装下我的两条前腿。剩下的部分正在努力往里挤。'),
        ('我和{pal}在{place}决斗。', '它先亮出一根羽毛，我立刻忘了我们为什么决斗。', '裁判宣布点到为止。我点了点它的鼻尖，它回赠一个喷嚏。'),
        ('我在{place}学会了读心术。', '鱼摊老板一看我，我就知道他在想「又是你」。', '我试着读自己的心，读出了一份很长的菜单。'),
        ('{place}的钟慢了一拍。', '我钻进去看了看，原来有只小鸟在里面等我合唱。', '我让它先别急着追。多出来的那一拍，够我再蹭蹭你。'),
        ('今天在{place}听见怪声，哗啦哗啦的。', '我亮爪！哦，是午饭在袋子里喊我。', '我躲在石头后面看了半天，发现是自己的冒险背包漏钱了！'),
        ('我和{pal}在{place}捉迷藏。', '躲在纸箱里实在太幸福了，我悄悄续住一晚。', '它数到十就来找我。我还在犹豫先藏脑袋还是先藏尾巴。'),
        ('我在{place}救了一只困在树上的风筝。', '现在轮到风筝下去喊人救我。', '它说带我兜风。以前我都不知道自己的耳朵能往后折那么远。'),
        ('我给{place}的泉水取名叫「喵」。', '喊它一声，山谷里就有十只猫答应。', '它咕嘟了一声，我猜是在纠正我的发音。'),
        ('我在{place}捡到一片鱼形树叶。', '夹在日记里，等秋天把整条鱼送来。', '放进水里试了试，它游得比我好多了。'),
        ('我陪{pal}巡逻到{place}，发现一串可疑的爪印。', '追了三圈，终于追上自己。', '{pal}说数数脚趾就能找到犯人。我赶紧把爪子藏进了肚子底下。'),
        ('{place}举办短跑赛。', '发令枪一响，我蹿到了树顶。裁判正在研究这算第几名。', '我提前冲过终点线，早到比赛还没开始。可惜，早了点。'),
        ('我给{place}的月亮盖好被子。', '结果它嫌热，从云朵底下伸出一只脚。', '还给它讲了睡前故事。讲到一半，我先把眼睛合上了。'),
        ('在{place}，{pal}问我的剑法师承何处。', '我指了指一只飞来飞去的蚊子。', '我挥了两下爪子，师父就从窗外飞进来了。嗡。'),
        ('我在{place}学织围巾，先把自己织进去了。', '现在围巾会走路，还会叫。', '{pal}说很暖和，但围巾不该一直问晚饭吃什么。'),
        ('我在{place}给一只蜗牛当保镖。', '护送了一整天，刚走出它家门口那片叶子。', '谁知下起了雨，它请我进屋躲躲。我只能把鼻尖放进去。'),
        ('{place}的魔法井说投一枚钱就能许愿。', '我许愿把钱还我。叮！真灵。', '我问能不能许个小一点的愿望，花半枚钱就好。'),
        ('我跟{pal}去{place}挖宝。', '挖出一把小铲子，看来宝藏希望我们继续努力。', '我们找到一箱去年的阳光，打开时还闻得到晒过的被子香。'),
        ('我在{place}开了间面包店。', '揉面我很拿手，就是每个面包上都有五朵小梅花。', '第一炉烤得太像我了。整整一天，顾客都在犹豫先吃哪只耳朵。'),
        ('{place}的守卫要检查我的行李。', '我张开嘴打了个哈欠，它说行，里面挺空的。', '翻到最后一个口袋，我才发现自己的爪子也装在里面。'),
        ('我给{place}画了一张地图。', '鱼摊有八处，回家的路只有一条，用心画得最粗。', '为了画准面包店的位置，我来回吃了好几趟。'),
        ('在{place}的露天剧场，我演一块勇敢的石头。', '谢幕后，{pal}才发现我睡着了。', '台下有人打开一包鱼干。石头动了，全场起立。'),
        ('今天在{place}学钓鱼。', '我盯着鱼漂，鱼盯着我。后来我们都忘了自己要干嘛。', '鱼竿太长，我把尾巴垂下去试了试。钓到一只螃蟹，救命！'),
        ('我在{place}发现一个会发光的洞。', '探头一看，原来是烤箱。里面的饼干很有前途。', '我往里喊了声喵，两颗萤火虫探出头来，嫌我按门铃太响。'),
        ('{place}的{pal}让我尝尝新做的果酱。', '盘子也让我顺便洗了，用的是舌头。', '甜得连我走回家时踩的脚印都招来了蜜蜂。'),
        ('我去{place}借了一本《如何成为猛兽》。', '第一页写着要有耐心。我直接翻到最后。', '作者的照片很眼熟。我眯起眼睛凑近一看，是面小镜子。'),
        ('我在{place}钓到一颗星星。', '它说想家了，我就把鱼竿举到最高，让它跳回去。', '它要我付夜班费，说自己昨天才刚值完夜。'),
        ('我和{pal}在{place}野餐，路过的蚂蚁也来凑热闹。', '最后它们负责把桌布抬回家。', '它们带来一颗糖，让我们切成三百份。'),
        ('今天的探险终点是{place}。', '出发前我先试了试睡袋，所以终点明天再说。', '我沿途留下鱼干做路标。回头一瞧，一队小猫正替我收拾。'),
        ('我在{place}给大家表演钻火圈。', '出于对胡须的尊重，临时改钻面包圈。', '我一鼓作气跳了过去，落地才听说还没点火。'),
        ('{place}的{pal}送我一双小靴子。', '我前脚很开心，后脚有点意见。', '我把它们装满干花，一步一阵香，打了一路的喷嚏。'),
        ('我在{place}偷听到两个蘑菇说悄悄话。', '蹲得太久，它们开始叫我大哥。', '它们商量着撑伞，过了一会儿，果然下起了雨。'),
        ('今天在{place}帮人找猫。', '看清告示上的画像后，我亲自去领了赏金。', '我钻进一只纸箱看看。里面已经有五位同行在休息。'),
        ('我在{place}的水洼里找到另一片天空。', '走快了会踩碎它，所以我一跳一跳地回家。', '我拨了拨水里的太阳。它碎成一把金鱼，游过我的爪尖。'),
        ('我在{place}拜访一位预言家。', '它说马上会有东西摔下来。我默默收回了桌边的爪。', '它说我的未来一片光明。刚说完，一只萤火虫停在了我的鼻尖。'),
        ('{place}有只会唱歌的茶壶。', '我给它伴奏，尾巴敲杯子，肚子负责打鼓。', '它请我帮忙吹口哨。吹了半天，只吹凉了两杯茶。'),
        ('我在{place}挖了个陷阱，铺上柔软的草，试躺了一下。', '好，已经抓到一只我。', '{pal}带着枕头来了。我决定把陷阱改成旅馆。'),
        ('我和{pal}到{place}交换秘密。', '我告诉它猫会说话，它答应只告诉森林里的树。', '它说尾巴会出卖心情。我赶紧按住尾巴，可耳朵也在偷笑。'),
        ('在{place}的舞会上，我跳了支独创的舞。', '等粘在爪上的糖纸掉下来，舞就结束了。', '我跳一步，{pal}就让一步。后来才知道我踩着它的围巾了。'),
        ('我在{place}碰见一朵着急赶路的蒲公英。', '我打了个喷嚏，送了它好远好远。', '它在我背上搭了一程。回家时我多了一条白尾巴。'),
        ('我在{place}发现一条会游泳的鱼干。', '揉揉眼睛，哦，是一条还没晒的。', '我追着它跑了两条街。风筝摊老板终于把线收起来了。'),
        ('我到{place}挑战迷宫。', '刚进门就从栏杆缝里钻了出去，设计师请我别再来。', '我凭香味找到了出口。准确地说，找到了工作人员的午餐。'),
        ('{place}的{pal}想学猫叫。', '我教了一下午，它只学会了听见开罐声就冲过来。', '它的第一声喵吸引来一整队猫。我已经开始收学费了。'),
        ('我在{place}给自己的影子量了身高。', '傍晚再量，它偷偷长成了大老虎。', '它趁我弯腰，把自己缩到脚底。原来它也怕量身高。'),
        ('我在{place}捡到一封写给春天的信。', '送给一颗种子后，它伸出小手接住了。', '我念给树枝听。它听完，偷偷冒出两只绿耳朵。'),
        ('我在{place}学做魔术，把一条鱼变没了。', '观众还想看，我说先等我消化一下。', '轮到把鱼变回来时，我的魔杖勇敢地请假了。'),
        ('我和{pal}在{place}发现了古代壁画。', '研究半天，原来是我上回来蹭的泥爪印。', '画上的猫举着一只爪。我也举起爪，隔了好久好久，击了个掌。'),
        ('我在{place}遇到一把迷路的钥匙。', '陪它挨家敲门，敲到最后，打开了我的饼干盒。', '它钻进八音盒转了两圈，整条街都跟着跳起舞来。'),
        ('我从{place}挑了一颗最圆的小石子送你。', '要是想我了，摸摸它，手感像我的鼻尖。', '它从我爪子里一路滚回了家，看来也很想见你。'),
        ('我在{place}练习轻功，落地一点声音也没有。', '因为落在了{pal}的蛋糕上。', '{pal}竖起满分牌时，我才发现自己还挂在晾衣绳上。'),
        ('我和{pal}约在{place}看日出。', '睁开眼正好赶上，虽然太阳是往下走的。', '我们把最早的一点光装进瓶里，想在你起床时再放一次日出。'),
        ('我在{place}碰到一个怕黑的幽灵。', '我送它回家，它送我回家。这样下去天就亮啦。', '它躲在我身后。我走到哪儿都披着一条会发抖的小白披风。'),
        ('我从{place}带了半口袋晚风回来。', '凑近点，里面还有几声没吹散的鸟叫。', '口袋破了个洞。没事，风记得路，它说一会儿就到。'),
        ('我去{place}修理坏掉的闹钟。', '拆开一看，零件刚好够我玩到明天早上。', '我把铃声换成了开罐声。测试时，全镇的猫都醒了。'),
        ('{place}的{pal}问我有几条命。', '我数了数最想和你一起过的明天，爪子不够用了。', '我说每次你叫我起床，都能看见我重新活过来。'),
    ),
    'count': (
        ('你今天完成了{count}项任务。', '我给每个对勾系上绳子，牵着它们逛了趟{place}。', '我把喜讯交给{place}的信鸽。它扇了扇翅膀，问这么大的好消息得几只鸽子抬。'),
        ('我把今天的{count}个对勾画给{place}的{pal}看。', '它问你是不是专门生产小鱼钩的。', '它说这画能挂进美术馆。我投了赞成票，还按了爪印。'),
        ('今天有{count}项任务领了奖励。', '我在{place}挑庆功蛋糕时，试吃得很有责任心。', '我跑去{place}给你选奖品，挑中了一张可以赖床的通行证。'),
        ('我带着今天的{count}枚任务印章去{place}过关。', '守卫只认肉垫，我就多盖了一枚。', '守卫听说是你的，专门给我开了扇通往点心铺的小门。'),
        ('今天完成了{count}项任务。', '我从{place}跑回来给你报喜，跑到一半想起你本人早就知道啦。', '我在{place}给你挑了束花，最香的那朵一路挠我的鼻子。'),
        ('{place}的{pal}问我今天带了什么宝贝。', '我把你攒的{count}个对勾一个个指给它看。', '我拿出今天的{count}枚任务星。给它看了两眼，就赶紧揣进了怀里。'),
        ('今天的{count}个对勾给我当了登山钩。', '我爬到{place}最高的屋顶，替你摘下一朵云。', '我顺着它们爬上{place}的钟楼，赶在整点前捂住了耳朵。'),
        ('我在{place}给今天的{count}项任务颁了奖。', '最辛苦奖归你，最会蹭奖归我。', '颁完才发现，奖状上的签名全被我踩成了小花。'),
        ('你完成了{count}项任务。', '我在{place}为你敲响大鼓。咚！嘿，肚皮还挺响。', '我在{place}点了根庆祝蜡烛。拍手太起劲，第一下就把它扇灭了。'),
        ('我把今天的{count}个对勾种在{place}。', '浇水的时候偷偷许愿，希望长出放假券。', '刚转身，它们就弯成了小躺椅。我替你试过，舒服！'),
        ('给今天的{count}项任务画完小红花，我才发现爪子红了。', '现在{place}一路都在开花。', '{place}的印章店递来一张名片，想聘我去上班。'),
        ('你收下了{count}份任务奖励。', '我在{place}给自己加了一份，趴在你的名字旁边歇会儿。', '我在{place}把奖励装进小袋，走一路，叮当声就给你鼓了一路掌。'),
    ),
    'card': (
        ('「{card}」刚亮起来，我就对着{place}的石头念了咒。', '它一动不动，定身术成功！', '石头变成一只小乌龟，慢悠悠地爬走了。它说早安。'),
        ('带着「{card}」去{place}探险，我逢人就亮一下卡。', '结果大家都问我能不能打折。', '我还没介绍完，{pal}已经帮我排好了下一场魔法演出的票价。'),
        ('我把「{card}」藏在{place}最安全的地方。', '现在有个小问题，谁记得是哪儿？', '我把它压在肚子底下。要想拿走，得先提供摸头服务。'),
        ('{place}的{pal}想看看「{card}」。', '我一翻口袋，先掉出来三条私藏的鱼干。', '我举得太高，一只路过的小鸟替它念了出来。'),
        ('我拿「{card}」照亮了{place}的小路。', '有颗星星一路跟着，可能以为我是它的同学。', '小虫们以为天亮了，排着队来找我要早饭。'),
        ('今天的魔法叫「{card}」。', '我在{place}偷偷练了个新招，隔空把你的嘴角抬高一点。', '我给{place}的许愿池演示了一遍，池里冒出一串猫爪泡泡。'),
        ('我在{place}大喊「{card}」！', '回声也喊了一遍。赚了，今天有两份魔法。', '早起的{pal}说，这可比闹钟管用多了。'),
        ('「{card}」在{place}的风里翻了个跟头。', '我跟着翻了一个，获得了满背草籽。', '我伸爪接住它。{pal}坚持说这招叫「猫掌吸星」。'),
    ),
    'gear': (
        ('我带着{gear}进了{place}。', '{pal}说我威风，我就假装走错路，又从它面前经过一遍。', '当地的{pal}请我守护一盘鱼。我请求换个经得起考验的岗位。'),
        ('我给{gear}画了一张通行证。', '到了{place}才发现，我忘了给自己办一张。', '{place}的门卫看了半天，问我这件装备几岁了。'),
        ('擦亮{gear}后，我在{place}的水池边照了好久。', '那只英俊的猫居然也有一件！', '我往前凑了凑，水底那只猫也想跟我碰鼻子。'),
        ('我在{place}报名参加装备展，展品是{gear}。', '观众一直排队摸我的脑袋，跑题啦。', '轮到我介绍时，扩音器把呼噜声传到了城外。'),
        ('我带着{gear}去{place}冒险。', '最险的一关是经过鱼摊，还得装作不饿。', '路上的小鸟一路跟着我，看来我的装备还缺个鸟窝。'),
        ('给{gear}取新名字时，{place}的{pal}提议叫「威风」。', '我有点舍不得，这名字我也想要。', '现在我一喊威风，半条街的狗都来了。'),
        ('我把{gear}放在{place}的枕头旁边。', '夜里做了个大侠梦，连呼噜声都带着剑气。', '早晨它比我多占了半张床。下回要单独收它的房费。'),
        ('我在{place}一边展示{gear}，一边练习帅气转身。', '第四圈，尾巴把我绊倒了。', '观众刚要鼓掌，我又转回来问他们哪边更好看。'),
    ),
    'boss': (
        ('本周的{boss}被打败啦！', '我在{place}发表获奖感言。第一句谢谢你，第二句打了个嗝。', '我去{place}领掌声，一鞠躬，头顶的小花环滚到了观众席。'),
        ('击败{boss}的徽章太亮了。', '我把它举过头顶，给{place}的夜市当了会儿月亮。', '{place}的{pal}借去照了张全家福，我也把胡子伸进了镜头。'),
        ('我带着{boss}的讨伐徽章去{place}拍照。', '摄影师让我收一收下巴，没说收哪一个。', '我头一回知道，笑得太开心会把眼睛笑没。'),
        ('本周赢了{boss}！', '我在{place}给你留了庆功宴的主座，旁边那个小盘子是我的座位。', '我在{place}向你敬了一杯牛奶。白胡子留了好久，舍不得舔掉。'),
        ('我把战胜{boss}的故事讲给{place}的{pal}听。', '讲到你出手的地方，它坚持要再听一遍。', '它听得入迷，连手里的松果都忘了啃。我也忘了收门票。'),
        ('{place}的吟游诗人要给咱俩写首歌。', '我负责讲击败{boss}的经过，它负责把喵翻译成人话。', '歌名就叫《打赢{boss}的那只猫和它最厉害的人》。'),
        ('打赢{boss}后，我去{place}挑了个奖杯。', '刚好装得下一整碗小鱼干，眼光不错吧。', '试了试大小，卷起尾巴刚好能睡进去。好奖杯！'),
        ('这周的{boss}倒下了！', '我在{place}排练胜利舞。四只脚各跳各的，场面十分热闹。', '{place}的钟楼为我们敲钟。我爬上去说轻一点，胜利的小猫要睡觉了。'),
    ),
    'play': (
        ('玩过逗猫棒，我跟着那根羽毛一路追到{place}。', '风停了，我的屁股还在蓄力。', '羽毛落在{pal}头上，我只好先礼貌地问它能不能跳一下。'),
        ('今天陪你玩过之后，我去{place}办了场捕羽毛讲座。', '示范扑空的部分尤其精彩。', '学生提问怎么才能抓得准。我把爪子举到嘴边，假装话筒坏了。'),
        ('我把今天的陪玩招式教给{place}的{pal}。', '它蹲下，摇屁股，然后一头扎进了草丛。', '它学会了拍爪，没学会松爪。我们只好牵着手逛了半条街。'),
        ('今天扑羽毛扑得太投入，我一路追到了{place}。', '看见云朵我也忍不住压低了身子。', '路过的鸟儿把翅膀收得紧紧的。'),
    ),
    'explore': (
        ('猫屋的探险结束了，我又在{place}发现一个包裹。', '打开一看，里面的{pal}也在探险。', '我拆掉三层包装，终于发现最好的礼物是外面那只纸箱。'),
        ('我给猫屋画了张寻宝图，带到了{place}。', '这才发现，路线全都通往我的饭碗。', '我把枕头画成了雪山，把饭碗画成了湖。'),
        ('探索完猫屋，我去{place}找放大镜。', '镜子一对准饼干屑，嘿，晚饭有着落了。', '我看了看自己的爪垫，第一次见到这么大的草莓软糖。'),
        ('从猫屋出发去{place}前，我认真检查了背包。', '里面少一样宝贝，我又跑回来蹭蹭你。', '{pal}提醒我带上指南针。我说只要厨房还香，我就能找到家。'),
    ),
    'name': (
        ('我在{place}的旅馆签下「{name}」。', '老板看了看那朵小爪印，问我是不是梅花派掌门。', '老板递给我一把房间钥匙，我去睡了前台的纸箱。'),
        ('{place}的{pal}喊了一声「{name}」，我只动了动耳朵。', '它又喊开饭，我整只猫都动了。', '真想把声音带回来给你听。它把我的名字叫得像首小曲。'),
        ('我在{place}捡到一枚空白勋章。', '刻上「{name}」，背面写「有人惦记的小猫」。', '我要把它送给「{name}」。我在镜子里练习了好几遍怎么道谢。'),
        ('我对着{place}的山谷喊「{name}」。', '回声叫我回家，语气学你学得还挺像。', '一群小鸟答了到。没想到我的名字这么受欢迎。'),
    ),
}


def _facts(db, day, today, rng):
    # The paid ledger survives task deletion. Never borrow the current cat's
    # equipment, name, or events for a historical entry.
    count = db.execute('SELECT COUNT(*) FROM paid WHERE day=?', (str(day),)).fetchone()[0]
    facts = {'count': count} if count else {}
    if day != today:
        return facts
    row = db.execute('SELECT data FROM kitten WHERE id=1').fetchone()
    p = json.loads(row[0]) if row else {}
    if p.get('dead'):
        return {}
    daily = p.get('daily', {})
    if daily.get('day') == str(day):
        if daily.get('count'):
            facts['count'] = daily['count']
        if daily.get('chosen') in CARDS:
            facts['card'] = CARDS[daily['chosen']]['name']
    boss = p.get('boss', {})
    monday = str(day - timedelta(days=day.weekday()))
    if boss.get('week') == monday and boss.get('hp') == 0 and boss.get('id') in BOSSES:
        facts['boss'] = BOSSES[boss['id']][0]
    gear = [ITEMS[k].name for k in p.get('equipment', {}).values() if k in ITEMS]
    if gear:
        facts['gear'] = rng.choice(gear)
    if p.get('played') == str(day):
        facts['play'] = True
    if p.get('explored') == str(day):
        facts['explore'] = True
    if p.get('name'):
        facts['name'] = p['name']
    return facts


def _compose(db, day, today):
    rng = random.Random(str(day))
    facts = _facts(db, day, today, rng)
    # Look on both sides of the requested date, including when the owner
    # unlocks old entries out of order. Keep even the punchlines apart.
    recent = db.execute('SELECT id,data FROM kitten WHERE id<0 ORDER BY abs(id+?) LIMIT 128',
                        (day.toordinal(),)).fetchall()
    pages = [json.loads(row[1]) for row in recent]
    seen = {(page['kind'], page['plot']): i for i, page in reversed(list(enumerate(pages)))}
    kinds = [key for key in facts if key != 'boss' and
             any(seen.get((key, i), 128) >= 48 for i in range(len(STORIES[key])))]
    monday = day.toordinal() - day.weekday()
    won = any(monday <= -row[0] < monday+7 and page['kind'] == 'boss'
              for row, page in zip(recent, pages))
    if 'boss' in facts and not won:
        kind = 'boss'
    else:
        fresh = [k for k in kinds if all(page['kind'] != k for page in pages[:2])]
        if len(fresh) > 1 and 'name' in fresh:
            fresh.remove('name')
        kind = rng.choice(fresh) if fresh and (not pages or rng.random() < .75) else 'trip'

    # New plots first, then the one furthest away. A changed name or a place
    # alone never suffices to repeat a joke while fresh plots remain.
    plot = max(range(len(STORIES[kind])),
               key=lambda i: (seen.get((kind, i), 128), rng.random()))
    opening, *endings = STORIES[kind][plot]
    previous = next((page for page in pages if page['kind'] == kind and page['plot'] == plot), None)
    ending = 1 - previous.get('ending', 0) if previous else rng.randrange(len(endings))
    tale = opening + endings[ending]
    starts = list(LANDMARKS)
    ends = list(PLACES)
    rng.shuffle(starts)
    rng.shuffle(ends)
    starts.sort(key=lambda key: any(page['place'].startswith(key) for page in pages[:14]))
    ends.sort(key=lambda key: any(page['place'].endswith(key) for page in pages[:6]))
    region = ''
    while True:
        for start in starts:
            for end in ends:
                place = region + start + end
                text = tale.format(place=place, pal=rng.choice(NEIGHBORS), **facts)
                # Check the complete archive, including pages hidden by diary edits.
                quoted = json.dumps(text, ensure_ascii=False)
                duplicate = db.execute('SELECT 1 FROM kitten WHERE id<0 AND instr(data,?) LIMIT 1',
                                       (quoted,)).fetchone()
                if not duplicate:
                    return dict(text=text, kind=kind, plot=plot, place=place, ending=ending)
        region += rng.choice(LANDMARKS) + '山下的'


# SQLite trim() otherwise only knows the ordinary ASCII space.
_SPACE = ''.join(chr(i) for i in range(0x3001) if chr(i).isspace()) + '\u200b\ufeff'


def has_content(body):
    """Use the same whitespace rules in the editor and the saved-note query."""
    return bool(body and body.strip(_SPACE))


def _unlocked(db, day, today):
    try:
        when = date.fromisoformat(day)
    except (TypeError, ValueError):
        return None
    if when > today or str(when) != day:
        return None
    if db.execute("SELECT 1 FROM diary WHERE day=? AND trim(body,?)<>''",
                  (day, _SPACE)).fetchone():
        return when
    return None


def has_journal(db, day: str) -> bool:
    """Probe availability without generating a page or fetching either text."""
    when = _unlocked(db, day, date.today())
    return bool(when and db.execute('SELECT 1 FROM kitten WHERE id=?', (-when.toordinal(),)).fetchone())


def read_journal(db, day: str) -> str | None:
    """Return a stable cat story only when this date has a saved personal note."""
    today = date.today()
    with db:
        when = _unlocked(db, day, today)
        if when is None:
            return None
        # ID 1 belongs to Cat. Negative calendar ordinals are separate pages
        # so normal pet saves and older database backups remain compatible.
        key = -when.toordinal()
        row = db.execute('SELECT data FROM kitten WHERE id=?', (key,)).fetchone()
        if row:
            return json.loads(row[0])['text']
        page = _compose(db, when, today)
        db.execute('INSERT INTO kitten(id,data) VALUES (?,?)',
                   (key, json.dumps(page, ensure_ascii=False)))
        return page['text']
