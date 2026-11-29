"""Authored three-type engineering questions for the single-file release.

This writes only IDs 051–054; user edits to other IDs remain intact.
"""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REF={
1:('NASA requirements guidance','https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/'),
2:('Linux DMA API guide','https://www.kernel.org/doc/html/latest/core-api/dma-api-howto.html'),
3:('TI pull-up selection','https://www.ti.com/lit/an/slva485/slva485.pdf'),
4:('Linux system sleep states','https://www.kernel.org/doc/html/latest/admin-guide/pm/sleep-states.html'),
5:('Linux locking documentation','https://www.kernel.org/doc/html/latest/locking/index.html'),
6:('RFC 1122 host communication layers','https://www.rfc-editor.org/rfc/rfc1122.html'),
7:('Linux SocketCAN','https://www.kernel.org/doc/html/latest/networking/can.html'),
8:('RFC 9293 TCP','https://www.rfc-editor.org/rfc/rfc9293.html'),
9:('AUTOSAR SOME/IP-SD R22-11','https://www.autosar.org/fileadmin/standards/R22-11/FO/AUTOSAR_PRS_SOMEIPServiceDiscoveryProtocol.pdf'),
10:('AUTOSAR layered software architecture R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_EXP_LayeredSoftwareArchitecture.pdf'),
11:('AUTOSAR CAN NM R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_CANNetworkManagement.pdf'),
12:('AUTOSAR DCM R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_DiagnosticCommunicationManager.pdf'),
13:('Linux ISO-TP','https://docs.kernel.org/networking/iso15765-2.html'),
14:('MCUboot design','https://docs.mcuboot.com/design.html'),
15:('AUTOSAR Dem R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_DiagnosticEventManager.pdf'),
16:('ISO functional safety overview','https://www.iso.org/publication/PUB200262.html'),
17:('NIST SP800-193','https://csrc.nist.gov/pubs/sp/800/193/final'),
18:('NASA requirements guidance','https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/'),
19:('Automotive SPICE PAM 4.0','https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf'),
20:('Linux fault injection','https://www.kernel.org/doc/html/latest/fault-injection/fault-injection.html')}
BANK=[]; COUNTS={}

def add(ch,title,question,options,correct,reasons,explanation,context,term,full,difficulty=3):
    i=COUNTS.get(ch,50)+1;COUNTS[ch]=i
    name,url=REF[ch]
    if len(options)==4:
        original=list(options.items());shift=(ch+i)%4
        rotated=original[shift:]+original[:shift]
        mapping={old:new for new,(old,_) in zip('ABCD',rotated)}
        options={mapping[old]:text for old,text in rotated}
        reasons={mapping[old]:reasons[old] for old,_ in rotated}
        correct=sorted(mapping[old] for old in correct)
    BANK.append(dict(id=f'ch{ch:02}-{i:03}',chapterId=f'ch{ch:02}',type='multiple' if len(correct)>1 else 'boolean',difficulty=difficulty,
      title=title,question=question,options=options,answers=correct,explanation=explanation,optionExplanations=reasons,
      knowledgePoints=[title],subchapterId=f'ch{ch:02}-s3',engineeringContext=context,
      commonMistakes=[f'误选“{options[key]}”：{reasons[key]}' for key in options if key not in correct],terminology=[dict(term=term,fullName=full,definition=explanation)],
      references=[dict(title=name,url=url)],tags=['工程判断','ADCU'],estimatedTime=75,version='1.1.0',verificationStatus='verified',relatedQuestionIds=[]))

def multi(ch,title,question,choices,explanation,context,term,full,difficulty=3):
    keys='ABCD';options={k:c[0] for k,c in zip(keys,choices)}
    add(ch,title,'【多选】'+question,options,[k for k,c in zip(keys,choices) if c[1]],{k:c[2] for k,c in zip(keys,choices)},explanation,context,term,full,difficulty)

def boolean(ch,title,statement,truth,explanation,context,term,full,difficulty=2):
    add(ch,title,'【判断】'+statement,{'A':'正确','B':'错误'},['A' if truth else 'B'],
      {'A':('判断成立。' if truth else '判断不成立。')+explanation,'B':('否定该说法不符合题设。' if truth else '该说法应被否定。')+explanation},explanation,context,term,full,difficulty)

multi(1,'车型变体接口审查','同一ADCU二进制用于两种车型，外部传感器版本不同。哪些项目需要分别核对？',[
 ('传感器时间戳基准和报文语义',True,'物理连接相同仍可能存在时基和数据语义差异。'),('只要CPU相同就不必再核对接口',False,'CPU型号不代表整车接口契约相同。'),('功能配置、缺省值和不支持状态的处理',True,'变体可能改变可用功能及异常分支。'),('用一个车型的通过结果自动替代另一车型验收',False,'复用证据需要适用性分析，不能自动外推。')],
 '复用软件必须核对变体边界、配置和接口假设；相同硬件或二进制不构成整车等价性证明。','车型复用评审需记录哪些证据可复用、哪些必须重新验证。','ICD','Interface Control Document')
boolean(1,'功能分配与部署分离','一个感知功能可以跨传感器、ADCU与网关多个物理节点实现，因此功能边界不必与单个ECU外壳完全重合。',True,'功能视角描述行为，物理视角描述实现载体；二者通过分配关系关联，不要求一一对应。','系统分配表应把跨节点依赖写清，不能只按外壳划分验证责任。','Allocation','Requirement Allocation')
boolean(1,'传感器接口等价性','更换摄像头后以太网Link Up正常，即可证明坐标系、时间戳和目标对象字段均与旧接口兼容。',False,'Link Up只提供物理/链路相关证据，应用语义、标定和时效性仍需按接口规范核对。','传感器替换验收要检查应用数据与整车行为，不可止于链路连通。','Interface','Interface Contract')

multi(2,'DMA缓冲区交接证据','非一致性DMA平台上，设备向CPU提交一帧数据前后，哪些证据与正确交接有关？',[
 ('CPU使用了正确的DMA映射及同步方向',True,'同步方向应匹配数据流及映射生命周期。'),('设备完成状态与CPU读取之间有正确顺序',True,'完成通知和读取顺序必须遵守平台API。'),('缓冲区地址是任意CPU虚拟地址即可',False,'设备地址与CPU虚拟地址不是可任意互换的概念。'),('增加固定延时即可代替所有权协议',False,'延时不保证设备完成、缓存同步及缓冲区生命周期。')],
 'DMA交接同时涉及地址、缓存/排序、设备完成和生命周期；单独看到中断或延时经过不能覆盖全部条件。','摄像头接收偶发读到旧帧时，应核查数据发布链而非盲目延时。','DMA','Direct Memory Access')
boolean(2,'地址空间与访问授权','两个处理器看到相同数值的地址，就必然访问同一物理存储对象。',False,'地址的解释取决于各自地址空间、MMU/IOMMU和总线映射；相同数值不构成同一对象的证明。','共享内存接口应明确地址类型和映射关系。','IOMMU','Input–Output Memory Management Unit')
boolean(2,'设备完成与函数返回','启动异步DMA的驱动函数返回后，若尚无完成证据，仍应按API约定保留设备正在使用的缓冲区。',True,'异步操作的完成不等于发起函数返回，提前释放可能造成设备访问失效内存。','缓冲区回收应绑定完成/取消协议而非普通函数返回。','Lifetime','Buffer Lifetime')

multi(3,'开漏共享线约束','多个兼容开漏输出共享一条信号线，选取上拉电阻应考虑哪些？',[
 ('总线电容及允许上升时间',True,'上拉与电容形成的充电过程影响上升沿。'),('只要阻值越小就一定越可靠',False,'阻值过小会增加灌电流并可能超出器件能力。'),('允许低电平电压与引脚灌电流能力',True,'输出需要在规定电流下满足低电平条件。'),('网络名字相同就可忽略电压容限',False,'同名网络不证明各器件耐压与阈值兼容。')],
 '上拉选择要兼顾边沿、漏电、逻辑阈值和灌电流，不能仅优化某一个指标。','共享唤醒线需联合核查所有连接节点的电气条件。','Open-drain','Open-drain Output')
boolean(3,'反向灌电路径','某外设断电时，另一节点持续向其输入脚施加高电平，仍需检查保护结构和反向灌电，即使正常供电电平兼容。',True,'掉电输入容限与正常工作电平兼容是不同条件，保护结构可能引入非预期供电路径。','低功耗测试应检查所有跨电源域信号的断电条件。','Back-power','Back-powering')
boolean(3,'弱上拉与强驱动','把开漏线上拉电阻任意减小，总能在不改变其他条件的情况下改善信号且没有代价。',False,'较小电阻可加快上升，但低电平灌电流与功耗上升，可能破坏输出低电平或额定条件。','上拉修改必须同时验证波形和电流，不能只看边沿变快。','Pull-up','Pull-up Resistor')

multi(4,'AP与监督单元下电握手','教学设计：AP请求下电，监督单元控制主电源。哪些处理可减少握手竞争？',[
 ('明确请求与ACK属于哪次下电事务',True,'事务或状态代次可识别延迟到达的旧ACK。'),('定义ACK前置条件及超时分支',True,'需要可判定的完成条件和未完成处理。'),('任何旧ACK到达都立即切电',False,'旧消息可能不对应当前下电事务。'),('忽略切电前又出现的有效唤醒事件',False,'并发事件需要由明确状态机和优先级策略处理。')],
 '握手需要事务关联、状态条件与超时/并发事件规则，具体策略由项目定义，不存在通用固定ACK时长。','下电联调需注入迟到ACK与再次唤醒，验证状态机不会误切电。','FSM','Finite State Machine',4)
boolean(4,'唤醒请求与工作态','检测到一个有效唤醒源，不必意味着AP已经完成启动并能提供全部应用服务。',True,'唤醒触发、供电恢复、启动和服务就绪是不同阶段，需要分别定义观测证据。','验收启动时间要明确从哪个事件到哪个可用接口。','Wakeup','Wakeup Validation')
boolean(4,'休眠模式上下文','某项目的Sleep名称可以直接用来推断另一项目所有电源域、RAM保留和唤醒源配置。',False,'状态名称是项目接口的一部分；需要核对资源、电源域和上下文保留的具体定义。','跨平台移植电源状态机时应按资源表对照，避免按名称照搬。','Retention','State Retention')

multi(5,'共享资源退出路径','任务可能持有一把或多把mutex并提前返回。哪些措施改善锁协议、减少资源遗漏或死锁？',[
 ('检查所有错误与取消路径是否释放已持有的锁',True,'只检查正常路径会遗漏资源泄漏和死锁。'),('所有任务遵守已定义的多锁获取顺序',True,'一致顺序可消除由相反锁顺序导致的一类循环等待。'),('把每个共享变量改为volatile即可替代锁',False,'volatile不提供互斥和线程间同步协议。'),('只提高任务优先级，不再检查阻塞路径',False,'调度优先级不能修复遗漏解锁或循环等待。')],
 '锁协议既包括访问约束，也包括生命周期和嵌套顺序；单纯调整调度无法替代正确资源管理。','故障注入应覆盖持锁期间的提前返回、取消和超时。','Mutex','Mutual Exclusion')
boolean(5,'独立任务与锁协议','一个任务能成功获取mutex，只能说明该锁当前允许它进入，不能证明其他未使用此锁的代码也受到保护。',True,'互斥约束依赖所有相关访问路径遵守同一个协议，不使用锁的访问不会自动被纳入。','源码审查应追踪完整共享数据访问集合。','Critical section','Critical Section')
boolean(5,'并发故障重现率','并发问题在加入大量日志后消失，即可证明原程序没有竞态或时序缺陷。',False,'日志可能改变线程调度和时间窗口，现象消失不是根因已消除的证据。','应结合最小侵入的时序取证与有针对性的同步分析。','Race condition','Race Condition')

multi(6,'信号有效性契约','接收方将报文中的raw转换为物理量时，哪些定义需要从通信接口中获得？',[
 ('位宽、符号和字节/位序',True,'这些条件决定raw提取和符号解释。'),('缩放、偏移和无效值编码',True,'数值转换与无效数据处理都属于信号语义。'),('只知道CAN ID即可推出所有信号定义',False,'标识符本身不包含完整信号布局和量纲。'),('总按CPU本机结构体布局直接解释线上字节',False,'编译器填充与本机字节序不等于线上协议。')],
 '解码要求从线上布局到有效性与物理语义的完整契约，不能从传输标识或本机布局推导。','接口变更需同时回归解码与无效值处理。','Serialization','Serialization')
boolean(6,'有限计数器回绕','教学4-bit循环计数器以15→0为正常回绕时，单凭该变化不能认定丢失15帧。',True,'序列差应按给定模数和接收窗口解释；有限计数器不能当无限单调整数使用。','Alive counter监控需定义回绕、复位与允许窗口。','Modulo','Modular Arithmetic')
boolean(6,'信号时间戳起点','接收任务从软件队列取出报文的时刻，必然就是传感器实际采样时刻。',False,'采样、发送、到达和任务处理是不同事件，队列和处理会引入延迟。','时效性需求应定义时间戳事件及跨时钟映射。','Signal age','Signal Age')

multi(7,'CAN观测证据分层','软件说“发送成功”，远端应用却没有响应。哪些核查能帮助区分问题层次？',[
 ('区分本地回环、控制器完成与真实线上采集',True,'不同观测点提供不同证据，回环不能证明远端收包。'),('看到任何ACK就认定目标应用完成业务',False,'ACK不等于指定应用已处理请求。'),('核对目标接收过滤和上层请求/响应关联',True,'物理帧有效仍可能在过滤或业务层被拒绝。'),('只改DBC单位而不检查收发链',False,'单位定义不能解释所有收发与过滤故障。')],
 '应沿软件、控制器、总线、目标接收与业务响应分层取证，不把单一完成状态外推为端到端成功。','ADCU集成测试需明确每一种“成功”的层级。','ACK','Acknowledgement')
boolean(7,'仲裁与应用时限','一个低优先级CAN帧未发生协议错误，也仍可能因竞争和排队错过应用截止时间。',True,'链路可靠性与时限满足是不同性质；正常仲裁等待也需要纳入最坏响应时间。','负载评估应检查单帧时限，不可只看平均错误率。','Deadline','Deadline')
boolean(7,'本机重启与物理故障','重复重启CAN控制器，能够无条件修复线束断路、终端缺失和收发器供电故障。',False,'软件重启不能直接消除这些电气根因，可能只是重置状态并再次触发相同错误。','恢复策略应包含故障解除证据和有界重试。','Bus-off','Bus-off State')

multi(8,'TCP应用报文边界','TCP客户端连续发送两个SOME/IP消息，接收端应怎样处理读取结果？',[
 ('维护缓冲区并按应用头中长度拆包',True,'字节流需要应用层长度或其他合法定界协议。'),('假定每次recv恰好返回一次send的数据',False,'TCP不保留这种调用边界。'),('处理一次读取含半个消息或多个消息的情况',True,'分段/聚合都可能发生，不能当作应用协议错误。'),('把TCP ACK当作对端业务已完成的证明',False,'TCP确认传输字节，不证明应用语义成功。')],
 'TCP提供有序字节流，应用层要独立完成消息定界、长度校验与业务关联。','DoIP/SOME-IP over TCP接收器必须处理拆包和粘包。','TCP','Transmission Control Protocol')
boolean(8,'Ping与端口监听','同一IP地址Ping成功，不能单独证明目标TCP端口处于监听且应用协议可用。',True,'ICMP可达性与TCP服务端口、路由策略和应用行为是不同验证对象。','分层诊断应继续检查端口、连接和业务响应。','ICMP','Internet Control Message Protocol')
boolean(8,'TCP累计确认范围','收到TCP累计ACK后，即可认定这些字节表达的ECU复位或刷写命令已经在应用层执行成功。',False,'传输层确认只对应字节接收，不代替诊断/应用响应或执行结果。','刷写工具必须继续等待对应层级的响应和状态证据。','TCP ACK','TCP Acknowledgement')

multi(9,'SOME/IP服务可用性证据','客户端曾经收到OfferService，但当前调用超时。哪些检查合理？',[
 ('服务条目的TTL及最近有效更新时刻',True,'历史Offer不能永久保证服务仍可用。'),('当前endpoint与方法调用的传输通道',True,'发现通道可用不等于方法端点和路由均可达。'),('看到SD组播就跳过目标端口核查',False,'SD与业务消息可能使用不同端点和网络策略。'),('用一次Offer替代所有后续可用性监测',False,'服务重启、过期和网络变化需要更新状态。')],
 '服务可用性应结合有效发现状态、端点和实际调用链路，不能只依赖曾经出现的Offer。','智驾中间件启动与重启联调需对齐SD与业务trace。','SD','Service Discovery')
boolean(9,'订阅确认与首个事件','订阅被确认后，在尚未满足事件发布条件时，不能仅凭尚无事件就立即判断协议违反。',True,'订阅建立与事件何时产生是不同条件，应核对接口中的触发、初始事件和周期约定。','订阅验收应写明是否要求初始通知以及观察时限。','Eventgroup','Event Group')
boolean(9,'请求标识跨重启','服务端重启后，客户端可永久把重启前的所有待处理请求状态原样复用，而无需任何会话或重启处理。',False,'重启可能使连接、订阅和请求上下文失效，应按协议及项目策略重新建立有效状态。','中间件恢复测试应包含旧响应、失效订阅和新会话。','Session','Session Context')

multi(10,'生成配置的一致性','AUTOSAR集成中接口配置已更新，生成代码和编译产物仍来自旧基线。应核查哪些？',[
 ('ARXML、生成器输入与输出的版本关联',True,'需要确认代码确实对应期望配置。'),('只看编译通过就认定配置已生效',False,'旧配置生成代码也可能通过编译。'),('实际烧录产物与测试所引用配置的关联',True,'编译正确不代表实车运行的就是该产物。'),('仅重命名发布包即可消除不一致',False,'文件名不会改变真实生成和构建关系。')],
 '配置正确性需要从输入、生成、构建到交付产物的可追踪证据，而不是单一编译成功标志。','集成故障应先排除不同配置基线混用。','ARXML','AUTOSAR XML')
boolean(10,'模块边界与调用链','一个发送PDU的API返回成功，是否已写到物理介质以及远端是否处理，应继续按对应模块语义和观测点验证。',True,'成功可能只是接收了异步请求或完成了局部动作，不能跨层扩展其保证范围。','AUTOSAR通信路径调试需要逐层确认返回值和通知语义。','PDU','Protocol Data Unit')
boolean(10,'Classic与Adaptive接口','Classic和Adaptive同属AUTOSAR，因此任意Classic模块配置可以不作转换直接作为Adaptive应用部署配置。',False,'两个平台的执行和配置模型存在差异，需核对具体接口、部署描述与运行时约束。','跨平台复用应依据接口契约而不是品牌名称。','AUTOSAR','AUTomotive Open System ARchitecture')

multi(11,'网络释放与整机休眠','应用释放通信请求后，ADCU仍然未休眠。哪些核查具有直接价值？',[
 ('其他请求者是否仍持有通信或电源保留',True,'一个用户释放不代表全部用户已释放。'),('NM及电源状态机是否满足各自转换条件',True,'网络状态与整机电源状态有独立约束。'),('立刻认定NetworkRelease函数未执行',False,'存在其他合法保留时，未休眠并不证明该调用失败。'),('只观察一个节点无Tx就认定全网已睡',False,'局部静默不能证明所有相关节点与电源域状态。')],
 '需要区分单个用户释放、网络进入可睡状态和整机具备下电条件，逐个追踪保留来源。','无法休眠问题应建立请求所有者和状态转换证据表。','NM','Network Management')
boolean(11,'节点角色与部分网络','部分网络设计需要明确哪些功能依赖哪些节点，不能只根据一个ECU“不直接发该业务数据”就决定把它休眠。',True,'网关、供电和监督等间接依赖也可能影响功能可用性，需要系统级依赖分析。','PNC分配评审应覆盖隐含基础服务依赖。','PNC','Partial Network Cluster')
boolean(11,'静默测量与观察扰动','测试仪接入后持续发送周期诊断请求，不会改变网络是否能够进入休眠的条件。',False,'诊断活动可能合法保持通信或唤醒状态，测量工具自身可能改变被测条件。','静态电流与网络休眠测试应明确测试仪行为和停止条件。','Observer effect','Measurement Perturbation')

multi(12,'诊断否定响应分层','已收到7F 22 22。哪些解释和后续动作合理？',[
 ('这是对0x22请求的否定响应，NRC为0x22',True,'三个字节分别是负响应SID、原请求SID和NRC。'),('核查该DID访问所需项目条件',True,'ConditionsNotCorrect需要结合服务与项目条件定位。'),('把最后一个0x22直接当作DID高字节',False,'NRC所在位置不是此负响应中的DID字段。'),('据此认定TCP连接一定断开',False,'已经收到UDS响应不能被解释为必然传输断连。')],
 '否定响应应先按UDS结构解码，再依据服务和项目访问条件取证，不能混为传输层失败。','DID访问拒绝应保留会话、安全状态和前提条件证据。','NRC','Negative Response Code')
boolean(12,'诊断条件状态化','某DID在扩展会话可读，不代表它在默认会话、任意安全状态或所有车辆运行条件下都可读。',True,'会话权限、安全状态与业务前提条件可以独立限制访问，需要查适用矩阵。','诊断测试应覆盖条件组合，而不只测试服务SID。','DID','Data Identifier')
boolean(12,'待处理响应与最终成功','收到7F 31 78后，可以不再等待最终UDS响应，并把RoutineControl业务直接记为成功。',False,'ResponsePending表示处理尚未最终完成，需按适用时序与策略继续等待最终结果。','耗时例程测试应区分处理中、完成与失败。','ResponsePending','Request Correctly Received – Response Pending')

multi(13,'ISO-TP重组失败证据','教学Classical CAN、normal addressing中FF后没有继续完成重组。哪些信息可帮助定位？',[
 ('对端是否收到FC及其中BS/STmin',True,'发送CF的行为受流控条件约束。'),('CF序列号及接收超时的时间关联',True,'序列和时限可区分缺帧、乱序与等待问题。'),('只根据第一个UDS SID认定整段payload完整',False,'上层SID出现不代表传输重组已完成。'),('把每个CF的PCI字节拼入应用数据',False,'传输控制信息不属于被重组的UDS数据。')],
 'ISO-TP故障需要同时观察流控、序列、长度与时间；上层payload只能在有效重组后解释。','刷写丢块问题应保留双向传输trace，不可只留UDS日志。','PCI','Protocol Control Information')
boolean(13,'DoIP通用头反码','教学DoIP通用头首字节为0x02、第二字节为0xFD时，两字节按位异或应为0xFF；这项检查本身不验证完整诊断业务。',True,'0x02 XOR 0xFD=0xFF只检查版本/反码关系，不能替代长度、负载类型与路由等检查。','头部局部合法不能被当成UDS成功的证据。','DoIP','Diagnostics over Internet Protocol')
boolean(13,'流控方向','在ISO-TP多帧传输中，FC通常由当前长报文的接收方发出，因此FC的发送方向不应仅凭“谁是诊断tester”固定写死。',True,'传输方向由本次数据流决定，tester也可能接收长响应并发送FC。','双向诊断trace需按当前分段传输实例确定角色。','FC','Flow Control')

multi(14,'升级断电验收边界','教学A/B升级设计声称“支持掉电恢复”。哪些测试证据相关？',[
 ('候选镜像写入与激活元数据提交阶段分别注入掉电',True,'不同持久化阶段可能有不同崩溃一致性风险。'),('重启后验证可信可启动路径或受控恢复路径',True,'恢复的成功判据不能只看更新函数返回值。'),('只断电一次且成功就推断所有时刻都安全',False,'一次观测不能覆盖多个临界提交窗口。'),('只检查文件字节写入完成，不检查激活状态',False,'镜像内容与启动选择元数据需要联合验证。')],
 '掉电恢复依赖镜像、激活状态和确认协议的一致性，测试应覆盖关键持久化边界。','升级验收要保存断电点、启动选择和最终运行版本的证据。','A/B update','Dual-slot Firmware Update')
boolean(14,'试启动与确认','支持试启动回退的教学设计中，新镜像首次启动不必立即等价于已经完成健康确认。',True,'试运行与确认是不同状态，确认策略需要结合预期功能健康和失败恢复定义。','健康确认过早可能掩盖启动后才出现的关键故障。','Image confirmation','Firmware Image Confirmation')
boolean(14,'兼容性与签名','镜像签名验证成功，即可证明镜像适用于任意硬件变体以及任意其他ECU版本组合。',False,'真实性不等于目标兼容性，还要核查硬件、接口依赖和允许的版本组合。','更新包验收需分别检查签名、目标标识和依赖约束。','Compatibility','Version Compatibility')

multi(15,'DTC状态与故障修复证据','清除DTC后故障根因尚未修复，哪些结论正确？',[
 ('清除诊断存储不等于移除物理故障',True,'诊断数据状态和被监控对象状态不同。'),('后续监控满足报告条件时可能再次置故障状态',True,'重新检测到相同根因可再次上报。'),('清除响应成功证明该部件已经维修完成',False,'服务成功只能证明相应诊断操作完成。'),('无需再运行监控即可确认系统恢复',False,'恢复需要适用的功能与监控证据。')],
 '应分别验证清除服务行为、监控重新运行和实际功能恢复，不把诊断存储当作被测对象本身。','维修闭环需要修复和复测，不能仅删除故障记录。','DTC','Diagnostic Trouble Code')
boolean(15,'诊断确认与保护响应','对危险温升的保护动作是否必须等待DTC确认，应由安全和系统需求决定，不能一概把DTC确认完成作为所有保护的前提。',True,'诊断记录的确认策略与控制保护时限可能不同，需要独立分配并验证。','热保护联调要分别观测检测、保护和诊断存储时间。','Fault reaction','Fault Reaction')
boolean(15,'温度滞回与传感器合理性','设置了温度滞回阈值后，就不再需要检查温度传感器断线、卡滞或不合理跳变。',False,'滞回抑制阈值附近反复切换，不替代对输入可信度的检测。','热管理测试应区分真实温度变化与传感器失效。','Plausibility','Sensor Plausibility')

multi(16,'安全机制集成假设','供应商安全手册要求特定配置和外部监督。集成方应采取哪些措施？',[
 ('将假设分配到设计、配置和测试证据',True,'器件安全能力依赖其使用条件得到满足。'),('仅保存安全手册文件即可认定满足假设',False,'文件存在不能证明实际系统符合条件。'),('分析未满足假设对安全目标的影响',True,'偏离条件需要安全论证和适当处理。'),('器件带有安全标签就可省略系统集成分析',False,'器件属性不能替代系统级安全分配与验证。')],
 '安全机制不是独立于使用条件的保证，集成过程需建立假设、实现和验证间的可追溯关系。','ADCU采用Safety Island时仍须验证外部供电、时钟和监督假设。','Safety manual','Safety Manual')
boolean(16,'安全状态场景依赖','同一系统在不同运行场景下，达到安全目标所需的受控状态或反应路径可能不同。',True,'安全反应应基于具体危险和运行条件定义，不能默认所有故障都使用相同动作。','评审降级策略时应说明车辆场景、可用功能和安全目标。','Safe state','Safe State')
boolean(16,'共因与双处理器','使用两个处理器，就能不加分析地认定它们不会因共享电源、时钟或环境因素同时失效。',False,'冗余通道仍可能共享失效原因，需要分析依赖和共因路径。','冗余架构评审不能只统计处理器数量。','DFA','Dependent Failure Analysis')

multi(17,'可信恢复路径','固件恢复接口需要在正常应用失效时工作。哪些设计有助于维持信任边界？',[
 ('恢复路径仍验证镜像授权与适用目标',True,'可恢复不意味着允许任意镜像被执行。'),('定义恢复机制自身的可信依赖和失效处理',True,'恢复功能必须有明确可用的信任基础。'),('永久关闭所有签名校验以保证不会变砖',False,'这会绕过正常固件保护目标。'),('把未经校验的版本字符串当作安装授权',False,'普通字符串不能提供真实性和授权证明。')],
 '恢复能力与可信安装需要同时设计；失效处理不能默认为无条件接受任意内容。','恢复接口也应纳入威胁建模和异常镜像测试。','Root of trust','Root of Trust')
boolean(17,'认证与授权区分','验证消息来自某个合法身份后，仍需判断该身份是否有权在当前条件下执行请求的操作。',True,'身份认证和操作授权是不同决策，合法身份可能只有有限权限。','诊断权限应绑定身份、角色、操作范围和会话条件。','Authorization','Authorization')
boolean(17,'新鲜度状态复位','若防重放依赖的计数状态在复位后丢失，就不能仅凭MAC算法未变而认定重启后的重放防护仍满足原设计。',True,'重启可能改变新鲜度判断，需要定义持久化、同步或重新建链策略。','安全测试应覆盖复位后的旧报文重放。','Freshness','Message Freshness')

multi(18,'需求可验证性修订','原文“ECU应尽快关闭”。哪些补充直接提高可验证性？',[
 ('定义计时起点、终点和最大允许时间',True,'没有事件和量化边界无法一致判定时限。'),('只把“尽快”换成“快速”，其他不改',False,'仍然保留不可量化的模糊词。'),('规定适用前提、超时分支和观测接口',True,'需要明确在哪些条件下测什么以及失败时的要求。'),('仅引用开发人员个人经验作为验收标准',False,'验收应形成双方可重复执行的明确条件。')],
 '可验证需求需有明确边界、条件、行为和判据；文字更强硬并不自动提高可测试性。','客户澄清应把模糊期望转成可观测且可追踪的要求。','Acceptance criteria','Acceptance Criteria')
boolean(18,'接口方向的参照边界','同一报文在发送ECU的接口文档中可为Tx，在接收ADCU的文档中为Rx；两者不因此矛盾。',True,'方向必须相对于各自定义的系统边界解释，而不是把一侧视角当作全局属性。','ICD应明确接口表的观察边界。','Tx/Rx','Transmit / Receive')
boolean(18,'需求原子性与字数','把多个独立行为和异常分支压缩成一句短句，就必然满足需求原子性。',False,'原子性关注是否包含可独立分配和验证的要求，而不只是句子长度。','评审时要检查义务和判据数量，不能只检查标点。','Atomicity','Requirement Atomicity')

multi(19,'基线变更闭环','按明确项目基线开展集成测试时，批准一个需求变更后应有哪些关联活动？',[
 ('识别受影响的设计、配置和测试工作产品',True,'变更影响可能跨多个层次和交付物。'),('保留批准内容、版本与实际交付产物之间的追踪',True,'需要证明测试和发布对应于已批准变更。'),('仅口头通知测试人员即可取消配置管理',False,'口头通知不能替代受控记录和版本关联。'),('只要测试通过就可删去所有问题与变更记录',False,'通过结果不消除问题、变更和基线追踪需求。')],
 '本题按Automotive SPICE 4.0过程语境讨论受控变更与配置关联，不把一次通过结果当成过程证据的替代。','OEM与供应商需能定位每次修改实际进入哪个受测版本。','Baseline','Configuration Baseline')
boolean(19,'过程版本限定','对过程名称和范围作评审时，应注明Automotive SPICE版本；不能把不同版本的过程标题不加说明地混成同一基线。',True,'版本变化可能影响名称和范围，过程映射必须有明确适用版本。','本题库ASPICE内容固定使用4.0语境。','PAM','Process Assessment Model')
boolean(19,'发布与测试基线','测试环境运行的二进制与发布候选包不一致，但名称相近，便可直接把测试结果归给发布候选版本。',False,'结果适用性需要产物身份、配置和环境的可追踪证据，名称相近并不构成同一基线。','发布评审应核对产物标识及其测试证据。','Configuration','Configuration Management')

multi(20,'假设驱动的故障定位','偶发休眠失败尚无根因，哪些调试方式更有信息价值？',[
 ('列出候选原因及各自可区分的观测结果',True,'可证伪预测帮助排除候选根因。'),('每次同时改动许多无关参数且不记录',False,'会丢失变化与结果之间的可解释关系。'),('固定条件进行对照，并记录仪器对系统的影响',True,'控制变量与观察扰动有助于验证因果假设。'),('只要重启后消失就将问题永久关闭',False,'现象暂时消失不能证明根因及恢复机制已解决。')],
 '故障定位需要在可重复条件下比较预测与证据，保留假设、注入和观察间的关系。','系统级调试报告应说明排除了什么以及用什么证据。','RCA','Root Cause Analysis')
boolean(20,'故障注入成功判据','注入超时后看见错误日志，只能证明某条观测路径执行，不能单独证明降级、资源释放和后续恢复都符合要求。',True,'检测、反应与恢复需要分别定义判据和证据，日志不代表全部安全/功能结果。','故障注入用例应覆盖动作、状态和恢复，而非只匹配日志。','Fault injection','Fault Injection')
boolean(20,'边界测试替代性','在一个正常输入上通过功能测试，就足以替代边界值、异常和压力条件下的验证。',False,'单个正常样本不能代表不同等价类或边界条件，更不能覆盖不同负载和故障模式。','测试范围应来自需求与风险，不可把正常路径通过外推为全场景通过。','Boundary value','Boundary Value Analysis')

# Extra priority-domain cases; still only the three supported objective types.
multi(4,'教学唤醒与休眠竞争','教学电源状态机在等待Shutdown ACK时收到新唤醒。评审应明确哪些？',[
 ('新唤醒是否取消、延后或重新开始本次下电事务',True,'需要定义事件在当前状态下的效果。'),('任何平台都必须无条件立即切电',False,'不存在由本教学模型推出的通用强制动作。'),('取消下电后如何处理迟到ACK和保留请求',True,'需要防止旧事务事件误作用于新状态。'),('用增加一个固定延时替代所有状态定义',False,'延时无法说明事件归属和状态合法性。')],
 '竞态需要通过状态、事件、条件和事务归属定义，处理策略是项目接口的一部分。','将迟到消息与新唤醒组合加入电源状态机测试。','Guard','State Transition Guard',4)
multi(7,'教学CAN负载算例','教学总线速率500 kbit/s，每秒2000帧，每帧按已含间隔/填充的150 bit计算。忽略重传。哪些结论成立？',[
 ('线上占用为300000 bit/s',True,'2000×150=300000 bit/s。'),('估算平均负载为60%',True,'300000/500000=0.6。'),('该平均值自动保证每个低优先级帧均满足截止期',False,'平均占用不足以证明最坏响应时间。'),('加入重传后仍必定保持同一占用率',False,'额外传输可能增大实际占用。')],
 '本题数值仅为教学输入。估算负载60%，但时限需结合优先级、突发和队列分析。','负载计算必须声明帧长和省略项，不可把平均值当时限保证。','Bus load','CAN Bus Load')
multi(8,'教学IPv4网段判断','教学IPv4子网192.0.2.128/26，采用传统非点到点主机地址规则。哪些结论成立？',[
 ('网络地址为192.0.2.128',True,'/26每段64个地址，该段从128开始。'),('广播地址为192.0.2.191',True,'该64地址段的最后一个地址是191。'),('192.0.2.192与其处于同一/26子网',False,'192是下一/26网段的起点。'),('传统可用主机数为64',False,'总地址64，扣除网络和广播后为62。')],
 '前缀/26留下6个主机位，总地址64；题设排除/31等特殊语义，不能混用计数规则。','静态IP验收应同时核对掩码、网段与保留地址。','CIDR','Classless Inter-Domain Routing')
multi(12,'UDS与DoIP确认分层','DoIP诊断消息已获传输/协议层确认，随后UDS返回7F 34 22。哪些结论成立？',[
 ('不能把此前的DoIP确认当作RequestDownload业务成功',True,'确认层次不同，业务仍可被UDS拒绝。'),('需要核查RequestDownload对应项目条件',True,'NRC 0x22要求结合服务的条件解释。'),('7F 34 22代表TransferData正响应',False,'这是0x34服务的否定响应。'),('只要TCP连接未断开就无需处理UDS拒绝',False,'传输存活不消除业务失败。')],
 '应分别记录传输连接、DoIP确认、UDS服务结果及实际刷写状态，不能互相替代。','刷写工具的成功状态应建立在正确的服务与阶段证据上。','UDS','Unified Diagnostic Services')
multi(13,'教学ISO-TP容量核查','教学Classical CAN、8-byte帧、normal addressing、FF携带6-byte应用数据、CF携带7-byte应用数据，待发payload共20 byte。哪些结论正确？',[
 ('FF之后还剩14 byte',True,'20−6=14 byte。'),('需要2个CF承载剩余数据',True,'14/7=2，无需第三个CF。'),('CF的PCI应计入应用payload的20 byte',False,'PCI是传输控制信息，应用长度不包含它。'),('无论接收方FC条件如何，都必须无限速连发CF',False,'仍须遵守适用流控和发送时序。')],
 '算例仅适用于题设帧格式和容量，不能外推为所有CAN FD或扩展寻址的分段规则。','诊断重组长度核查应先固定寻址和链路帧容量。','ISO-TP','ISO 15765-2 Transport Protocol')
multi(18,'教学下电时限分配','教学串行下电链路总预算300 ms，AP准备180 ms、存储提交60 ms、其他处理20 ms。哪些判断正确？',[
 ('按串行相加已使用260 ms',True,'180+60+20=260 ms。'),('在题设下剩余预算为40 ms',True,'300−260=40 ms，尚未另行分配其他开销。'),('即使各阶段并发也必须机械相加为同一最坏路径',False,'并发场景应分析真实依赖和关键路径。'),('平均耗时小于300 ms即可证明所有情形满足截止期',False,'截止期验证需要适用最坏条件及测量边界。')],
 '预算分配以题设串行依赖为前提，剩余40 ms不自动覆盖测量误差、抖动和新增处理。','需求评审应明确依赖、裕量和最坏条件。','Timing budget','End-to-End Timing Budget')

def main():
    assert len(BANK)==66,len(BANK)
    path=ROOT/'question_bank.json'
    payload=json.loads(path.read_text(encoding='utf-8-sig'))
    rows={q['id']:q for q in payload['questions']};rows.update({q['id']:q for q in BANK})
    payload['questions']=sorted(rows.values(),key=lambda q:(q['chapterId'],q['id']))
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Added/upserted {len(BANK)} curated objective questions; active total={len(rows)}')

if __name__=='__main__':main()
