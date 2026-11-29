"""Authored r03 objectives: power, embedded software, CAN/LIN, CAN NM.

Produces staging only; never modifies the user's authoritative question bank.
"""
import hashlib
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCES={
'rpm':('Linux runtime PM device framework','https://docs.kernel.org/power/runtime_pm.html'),
'irq':('Linux system suspend and device interrupts','https://docs.kernel.org/power/suspend-and-interrupts.html'),
'lock':('Linux lock types and rules','https://docs.kernel.org/locking/locktypes.html'),
'barrier':('Linux kernel memory barriers','https://docs.kernel.org/core-api/wrappers/memory-barriers.html'),
'can':('Linux SocketCAN documentation','https://docs.kernel.org/networking/can.html'),
'nm':('AUTOSAR CAN Network Management R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_CANNetworkManagement.pdf'),
'c':('WG14 N1570 C11 committee draft','https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf'),
'lin':('Microchip LIN checksum modes','https://onlinedocs.microchip.com/oxy/GUID-D6315DA4-4399-4D39-80F4-F1F66A173640-en-US-4/GUID-3C5E0112-DE30-4F38-A65C-84B378E658CE.html')}
BANK=[];COUNTS={};CHECKS=[]

def add(ch,title,question,kind,choices,explanation,context,refs,difficulty=3,**extra):
    index=COUNTS.get(ch,0)+1;COUNTS[ch]=index
    identity=f'ch{ch:02}-r03-{index:03}'
    choices=list(choices)
    if kind!='boolean':random.Random(int.from_bytes(hashlib.sha256(identity.encode()).digest()[:8],'big')).shuffle(choices)
    options={chr(65+i):row[0] for i,row in enumerate(choices)}
    answers=[chr(65+i) for i,row in enumerate(choices) if row[1]]
    reasons={chr(65+i):row[2] for i,row in enumerate(choices)}
    prefix='【多选】' if kind=='multiple' else '【判断】' if kind=='boolean' else ''
    BANK.append(dict(id=identity,chapterId=f'ch{ch:02}',subchapterId=f'ch{ch:02}-s3',type=kind,difficulty=difficulty,
       title=title,question=prefix+question,options=options,answers=answers,explanation=explanation,optionExplanations=reasons,
       knowledgePoints=[title],engineeringContext=context,commonMistakes=[f'误选“{row[0]}”：{row[2]}' for row in choices if not row[1]],
       terminology=[dict(term=title,fullName=title,definition=explanation.split('。')[0]+'。')],
       references=[dict(title=SOURCES[key][0],url=SOURCES[key][1]) for key in refs],relatedQuestionIds=[],tags=['ADCU','工程应用','r03'],
       estimatedTime=100 if difficulty>=4 else 75,version='1.2.0',verificationStatus='verified',**extra))
    return identity

def single(ch,title,question,right,wrong,explanation,context,refs,difficulty=3,**extra):
    return add(ch,title,question,'single',[(right[0],True,right[1])]+[(t,False,r) for t,r in wrong],explanation,context,refs,difficulty,**extra)

def multiple(ch,title,question,choices,explanation,context,refs,difficulty=4,**extra):
    return add(ch,title,question,'multiple',choices,explanation,context,refs,difficulty,**extra)

def boolean(ch,title,question,truth,explanation,context,refs,difficulty=3,**extra):
    return add(ch,title,question,'boolean',[('正确',truth,('成立：' if truth else '不成立：')+explanation),('错误',not truth,('不能否定题设：' if truth else '应否定该推断：')+explanation)],explanation,context,refs,difficulty,**extra)

def check(identity,inputs,expression,expected,reason,tolerance=1e-9):
    CHECKS.append(dict(questionId=identity,inputs=inputs,expression=expression,expected=expected,tolerance=tolerance,reason=reason))

# ch04 — device-level power transitions, resource dependencies and evidence.
single(4,'Runtime PM Error-path Reference','Linux驱动使用pm_runtime_get_sync()，返回负错误后直接return，长时间运行后设备不再runtime suspend。优先核查什么？',
 ('错误路径是否遗留已递增的usage counter','get_sync即使失败也保留引用计数增加，必须按API语义平衡。'),
 [('把错误返回解释为引用一定未增加','这与get_sync的错误路径语义不符。'),('仅把autosuspend延时改短','计数非零时，缩短延时不能修复泄漏。'),('先关闭所有父设备电源再处理引用','可能破坏依赖，未修复计数生命周期。')],
 '应区分get_sync与resume_and_get的失败语义，使用适当错误补偿或选择失败时不遗留引用的接口。证据应包括调用结果和逐路径get/put平衡。','传感器重试路径中的PM引用泄漏可能只在偶发恢复失败后出现。',['rpm'],4,
 codeBlock='ret = pm_runtime_get_sync(dev);\nif (ret < 0)\n    return ret; /* inspect the usage-counter contract */',language='c')
single(4,'Runtime PM Sysfs Override','设备已启用runtime PM且没有业务流量，但power/control为on。哪项解释最符合Linux语义？',
 ('用户策略禁止该设备runtime suspend，启用框架不等于允许省电','on与auto控制允许性，和是否启用runtime PM并非同一维度。'),
 [('on强制设备立刻进入最低功耗','该值的语义相反。'),('on证明usage counter一定泄漏','策略本身即可阻止runtime suspend，不能据此推断泄漏。'),('该值只影响整车KL15，不影响设备运行态','这是设备runtime PM控制接口。')],
 '应同时核查enable/disable、allow/forbid、usage与依赖，不能只凭没有业务访问判断框架失效。','测试脚本遗留的sysfs策略也应纳入低功耗复现条件。',['rpm'])
single(4,'Autosuspend Last-busy Timestamp','教学设备规定最后一次I/O完成后至少空闲100ms才允许挂起；代码在I/O开始时记录last_busy，I/O持续80ms。直接用该时间做空闲判断有何风险？',
 ('可能在I/O完成仅20ms时就认定已空闲100ms','计时事件选错，活动持续时间被误计为空闲。'),
 [('一定让设备永远不能挂起','该错误通常可能过早到期，不必然永久保活。'),('仅改变采样频率即可修复计时起点','频率不能替代正确的事件定义。'),('从I/O开始计时与完成计时恒等','在非零I/O持续时间下二者不等价。')],
 '本题空闲窗口从最后I/O完成计时，是明确教学契约；要让last_busy更新位置、引用保护与真实访问生命周期一致。','异步传感器事务应在正确的完成/释放边界更新活动信息。',['rpm'])
single(4,'Suspend IRQ Wake Routing','Linux驱动添加IRQF_NO_SUSPEND后仍不能从系统睡眠唤醒。首先应怎样解释？',
 ('保持中断在挂起流程中可用不等于配置了平台唤醒路径','还应核对适用的wakeup配置和enable_irq_wake语义。'),
 [('该标志保证任意中断自动成为唤醒源','Linux明确区分普通处理中断与系统wakeup。'),('因此必须给同一设备同时无条件设置所有唤醒标志','相互冲突的配置可能违反API规则。'),('只能是AP应用线程没有轮询该IRQ','系统睡眠唤醒不能依靠已暂停的普通应用轮询。')],
 '应区分IRQ保持使能、平台唤醒路由和正常handler执行；具体系统睡眠态和共享IRQ还可能改变行为。','唤醒驱动评审应查平台中断控制器与PM配置，而不是仅检查request_irq参数。',['irq'],4)
single(4,'Suspended-device Register Access','设备已runtime suspended，另一个调试线程直接读取其MMIO寄存器导致异常。最合理的修复方向是什么？',
 ('让调试路径也遵守设备恢复/引用与访问可用性协议','调试访问也属于设备使用，不能绕过电源生命周期。'),
 [('只把读取改成volatile即可保证供电','volatile不恢复电源、时钟或设备可访问性。'),('固定多读三次必然消除异常','重复访问不可用设备并不建立合法状态。'),('永久忽略所有读异常仍宣称状态可信','没有有效读数就不能据此判断设备状态。')],
 '设备suspended意味着访问可能不可用；应在适用上下文用正确PM协议获取可访问状态，并处理恢复失败。','生产调试接口、健康监测和运维路径同样要参与电源管理。',['rpm'])
single(4,'Power Parent-child Dependency','子设备已被驱动标为active，但其runtime PM暂未使能；父设备因此不能省电。哪个排查方向最合理？',
 ('核对父子活动依赖及子设备状态初始化是否真实','子设备active状态即使其PM未启用也可能阻止父设备挂起。'),
 [('子设备PM未启用就一定不影响父设备','初始化状态与父设备依赖仍需分析。'),('只修改父设备电流阈值即可解除依赖','电流阈值不修复逻辑活动依赖。'),('给父设备更多空闲时间必然解决','持续active依赖不是纯等待问题。')],
 '框架状态需反映硬件可用性，初始化/探测阶段尤其要审查active状态与依赖计数是否一致。','相机链路中的桥接器、PHY与控制器可能形成多级电源依赖。',['rpm'],4)
qid=single(4,'Wake Burst Average Current','教学模型：每秒有一次5ms唤醒，唤醒时80mA，其余995ms为0.2mA。忽略转换过程，平均电流约多少？',
 ('0.599mA','按时间加权：80×0.005+0.2×0.995=0.599。'),
 [('80.2mA','不能直接相加互斥状态的电流。'),('0.4mA','遗漏了995ms休眠阶段的电流。'),('40.1mA','两状态持续时间并不各占一半。')],
 '教学平均值为0.599mA；实际还需测量转换电流和周期漂移。短时唤醒可显著抬高长窗口平均值。','暗电流验收需保留时间窗和脉冲活动证据，不能只看最低稳定点。',['rpm'])
check(qid,{'active_mA':80,'sleep_mA':.2,'wake_ms':5,'period_ms':1000},'(active_mA * wake_ms + sleep_mA * (period_ms-wake_ms)) / period_ms',.599,'按互斥状态持续时间加权，结果单位mA。')
single(4,'Late-pending Wake Event','教学协议要求检查pending wake后才进入不可逆关电。检查与实际关电之间仍能产生新wake，且没有原子握手。核心缺口是什么？',
 ('检查后到关电间存在事件丢失窗口，需要同步或可重试提交协议','单次检查不能覆盖随后产生的事件。'),
 [('wake没有发生在首次检查前，所以可永久丢弃','这需要项目明确定义，不能由检查时序自动推出。'),('把检查日志打印得更详细即可保证无竞争','日志不提供原子性，也可能扰动窗口。'),('给wake固定较低优先级就等价于保存事件','优先级不建立事件保留或提交关联。')],
 '本题是项目状态提交模型，不指定所有OEM的唤醒优先级；需要明确事件锁存、提交、回退和再次检查的关系。','应在检查后、切电前的窄窗口注入唤醒以验证协议。',['irq'],4)
single(4,'Current-probe Bandwidth','同一教学ECU，低带宽仪表读到0.3mA，示波器分流测量显示周期性高脉冲。验证静态电流需求时最应怎样处理？',
 ('先定义需求的平均/峰值/时间窗，再用适合带宽和量程的测量求证','两种读数可能针对不同统计量，需对齐测量定义。'),
 [('直接选择更小读数作为通过证据','读数大小不是适用性依据。'),('只要看到峰值高就认定平均电流必不合格','峰值与时间平均不同，需结合占空比。'),('仅增大软件超时即可校准电流仪','超时不替代测量链的校准与定义。')],
 '电流需求必须定义统计窗口和工作条件；还需考虑量程切换、分流压降和仪器引入的供电扰动。','低功耗验收记录应让另一工程师能重现同一测量。',['rpm'])
qid=single(4,'Parallel Shutdown Critical Path','教学下电：任务A清理70ms与任务B清理110ms并行，二者都完成后串行提交状态20ms。无其他开销，最短总时长是多少？',
 ('130ms','并行清理取max(70,110)，再加提交20。'),
 [('200ms','这把并行阶段错误地串行相加。'),('110ms','遗漏了后置串行提交阶段。'),('90ms','只看较快任务不能保证另一个任务已完成。')],
 '题设依赖图给出关键路径110+20=130ms；实际最坏时间还需增加调度、I/O与同步开销。','AP多模块下电预算应按真实依赖图分配，而非只汇总平均耗时。',['rpm'])
check(qid,{'cleanup_a_ms':70,'cleanup_b_ms':110,'commit_ms':20},'max(cleanup_a_ms,cleanup_b_ms)+commit_ms',130,'题设仅清理阶段并行，提交在两者之后。')

multiple(4,'Suspend IRQ Review Evidence','共享IRQ设备偶发阻止系统挂起。哪些检查有助于区分中断配置与设备挂起不完整？',[
 ('检查各共享handler是否会访问已挂起设备',True,'共享线仍触发时，不合法寄存器访问可能引发异常。'),('记录IRQ标志、wakeup配置与挂起阶段',True,'必须区分NO_SUSPEND和系统唤醒中断语义。'),('给所有设备同时加NO_SUSPEND与enable_irq_wake',False,'同一设备无条件组合这两者不符合正常规则。'),('只看业务线程已停就忽略中断层',False,'中断仍可能访问硬件或阻止挂起。')],
 '应把共享中断的所有用户、设备可访问性和挂起阶段联系起来，不能只改一个驱动的标志。','系统休眠联调需把IRQ事件与各设备PM回调对齐。',['irq'])
multiple(4,'Transactional Power Rollback','教学电源准备顺序是获取资源R1，再获取R2；R2失败时需撤回本次准备。哪些做法合理？',[
 ('仅释放本次已成功获取的R1引用',True,'回滚必须依据实际成功步骤，避免少释放或释放未拥有资源。'),('给资源引用记录清晰的所有者和获得状态',True,'错误退出需要可判定的资源清单。'),('把全系统所有R1引用清零',False,'这会破坏其他合法使用者。'),('把错误码改成成功以继续关电',False,'未完成准备的条件不能靠返回值伪造。')],
 '分阶段上/下电准备需要补偿路径，回滚只撤销本事务拥有的资源，不等于全局复位。','多个传感器共享电源域时，要验证一个失败消费者不会关闭另一个消费者的资源。',['rpm'])
multiple(4,'Expired Keep-alive Generation','AP重启后旧会话的保活续租延迟到达，新会话已建立。教学租约模型应明确哪些？',[
 ('租约绑定会话代次或等价身份',True,'可拒绝来自过期会话的续租。'),('定义旧会话终止、到期与新会话请求的关系',True,'恢复过程中需有明确的接管和清理策略。'),('所有相同来源端口的旧消息永久有效',False,'端口重用不证明消息属于当前会话。'),('每收到一包就永久延长所有用户的保活',False,'消息归属与作用范围不应被抹平。')],
 '恢复不只是重新连接，还要隔离旧会话对当前电源保留状态的影响；策略为题设项目设计。','联调可注入重启前缓存的续租消息，观察是否形成无主保活。',['rpm'])
multiple(4,'Autonomous Suspend Test Isolation','为了测量无人操作时的低功耗，哪些测试环境信息应固定或记录？',[
 ('调试串口、周期探测与远端诊断是否持续活动',True,'测量环境本身可能产生使用和唤醒请求。'),('网络负载及供电条件',True,'外部事件和电源条件会改变状态进入及电流。'),('只保留最终一个平均值，不记时间窗',False,'缺少统计定义就难以解释脉冲活动。'),('仅以屏幕熄灭作为所有电源域已关闭的判据',False,'显示状态不定义全部内部资源状态。')],
 '应把目标工作条件与测试工具影响分开记录，低功耗结论必须有对应状态和测量证据。','测试脚本应能重建一次干净的无人操作窗口。',['rpm'])
multiple(4,'Suspend-resume Reset Interpretation','某外设resume后配置丢失。哪些证据有助于区分上下文未保留与恢复流程遗漏？',[
 ('该电源/复位域在目标状态中的保留要求',True,'首先确认硬件设计是否承诺保留。'),('电源、reset波形与restore寄存器写序列',True,'可判断是否发生复位及恢复是否完成。'),('仅凭状态名字含standby就认定所有配置必须保留',False,'名称不能代替具体资源契约。'),('寄存器读零就直接认定Flash损坏',False,'寄存器丢失可能由复位或掉电造成，不等于非易失存储故障。')],
 '需要把电源域、复位域和驱动恢复职责共同分析，而非先假定任何一层必然有错。','ADCU外设恢复验证应覆盖冷启动与不同低功耗深度。',['rpm'])
multiple(4,'Re-entrant Power Request Handling','教学PM服务异步处理请求；相同请求可能重发，回调也可能迟到。哪些协议属性有帮助？',[
 ('重复请求可识别并按定义幂等处理',True,'避免同一逻辑请求重复获取引用或重复切换。'),('回调关联请求ID/代次并检查当前状态',True,'迟到响应不能无条件作用于新事务。'),('把每次重发都当作新的永久保留',False,'可能累积无法释放的引用。'),('按收到顺序执行所有过期动作且不检查状态',False,'到达顺序未必等于当前事务有效顺序。')],
 '异步控制应显式处理重复与过期消息，记录状态与请求关联可使恢复行为可验证。','通过重发、取消、重启和迟到回调组合测试保留计数。',['rpm'])

boolean(4,'Wake IRQ Handler Timing','在Linux系统挂起的特定阶段，配置为系统唤醒的IRQ可以触发挂起中止或唤醒，但不能据此假定普通设备handler当时已按工作态执行。',True,
 '系统唤醒路径和普通handler调用时机不同，需要结合挂起阶段理解；唤醒事件可先被记录为pending。','不能依赖普通handler立即读取已挂起的硬件来证明唤醒来源。',['irq'],4)
boolean(4,'Runtime Disable Is Not Power-off','调用pm_runtime_disable()后就可以不检查硬件状态，直接认定设备电源已经关闭。',False,
 '禁用runtime PM框架不等价于完成挂起或切断电源，软件状态也可能与硬件状态失去同步。','维护路径需明确谁负责实际资源状态，而不能把管理开关当作测量证据。',['rpm'])
boolean(4,'Successful Resume Ownership','pm_runtime_resume_and_get()返回成功意味着本次持有的使用引用仍需在相应生命周期结束时平衡释放。',True,
 '该接口成功后增加usage counter；完成后遗漏对应释放仍可能长期保活。','简化错误路径并不免除正常和取消路径的引用生命周期审查。',['rpm'])
boolean(4,'Suspend Measurement Causality','一次移除调试器后电流降低，就足以证明所有CPU休眠异常的唯一根因都是调试器。',False,
 '该对照提供线索，但独占因果结论还需控制其他变量、重复测量及状态证据。','测量结论应限定适用配置和试验条件，避免把相关性扩大成唯一根因。',['rpm'])

# ch05 — concurrency, lifetime and real-time reasoning.
single(5,'Queued Stack-buffer Lifetime','任务把局部数组地址放入异步发送队列后返回，另一个任务稍后才使用该地址。最直接的问题是什么？',
 ('消费者可能访问已结束生命周期的栈对象','队列保存指针不自动延长所指对象的生命周期。'),
 [('只要数组是volatile就永远有效','volatile不改变对象的存储期。'),('每次进入函数都会复用同一地址，因此数据必正确','地址复用反而可能让新栈内容覆盖旧数据。'),('只要队列操作有mutex，就不再需要管缓冲区生命周期','互斥与所指对象存活是不同约束。')],
 '异步接口必须明确是复制数据、转移所有权还是借用缓冲区，并给出借用结束证据。','ADCU异步日志、CAN发送和图像处理都可能出现此类悬空引用。',['c'],4,
 codeBlock='void send_status(void) {\n    uint8_t frame[8] = {0};\n    enqueue_pointer(frame);\n}',language='c')
single(5,'Native Structure on Wire','两个编译目标使用同一C结构体声明，却直接按sizeof(struct)发送，接收字段错位。最合理的根因类别是？',
 ('把本机对象布局当成线上序列化契约','填充、对齐、类型表示和字节序都可能影响原始布局。'),
 [('函数名字不一致导致IP包自动错位','函数名不定义报文字节布局。'),('只要加packed就解决所有端序和表示问题','紧凑布局也不自动建立字节序、字段编码和兼容规则。'),('相同源代码必然在所有ABI生成相同布局','这不是C语言对跨平台布局的一般保证。')],
 '应逐字段定义和验证线上编码，不能把sizeof及本机布局视作跨处理器协议。','跨AP/MCU共享协议需配套已知字节向量，而非仅比较结构体源码。',['c'])
single(5,'Publish-before-ready Ordering','生产者写payload后设置ready，消费者先看到ready却读到旧payload。仅改ready为volatile为何不足？',
 ('它不独立建立跨线程/核的发布与获取顺序协议','需使用适用同步原语及匹配的内存顺序。'),
 [('volatile会自动清空所有处理器缓存','这超出了volatile的作用。'),('只要消费者把读取频率提高就保证顺序','轮询频率不能建立内存排序。'),('变量名改为atomic_ready就具有原子语义','标识符名称不赋予同步属性。')],
 '需同时考虑数据访问是否存在语言层数据竞争以及平台发布顺序，不能靠普通可见性修饰词构建协议。','共享缓冲区与mailbox通知应有明确的发布/消费边界。',['barrier','c'],4)
single(5,'Lost Wakeup Predicate','教学等待协议：消费者检查empty后准备睡眠，生产者在两步之间入队并通知；通知没有保留。怎样从根本上避免丢唤醒？',
 ('用受同步保护的持久条件和正确等待原语重新检查谓词','等待必须与条件检查形成可证明的协议。'),
 [('仅把通知重复发送三次就保证不丢','次数有限不等价于消除竞争窗口。'),('只给消费者更高优先级','优先级不把两步变为原子协议。'),('认为通知发生过就可永久忽略队列条件','通知不是队列真实状态的替代。')],
 '应等待“条件成立”，而不只是一次瞬时通知；检查、排队等待和唤醒之间必须正确协调。','异步诊断任务或传感器队列的偶发长等待应检查丢唤醒窗口。',['lock'],4)
single(5,'Local IRQ Disable on SMP','双核系统上，核0仅关闭自己的本地IRQ来保护一个共享对象，核1仍可修改。哪项判断正确？',
 ('本地中断屏蔽不是跨核互斥，需要适用的跨核协议','关中断只约束本CPU相关执行路径。'),
 [('核0关中断会使所有CPU同时停止访问','这不是本地IRQ控制的一般语义。'),('共享对象自动成为线程局部变量','对象作用域不因中断状态改变。'),('核1的访问一定被MMU拒绝','访问授权与互斥是不同机制。')],
 '应根据所有访问上下文选择锁、原子或其他协议；不能把CPU局部排斥误认为系统全局排斥。','多核Safety Island或AP迁移后，原单核临界区策略可能失效。',['lock'])
single(5,'Completion While Holding Worker Lock','任务持有mutex M后等待worker完成，而worker必须先获取M才能报告完成。最直接的风险是什么？',
 ('形成等待环：等待者持有完成方所需资源','提升worker优先级也不能让它获得被等待者持有的M。'),
 [('一定只是CPU太慢，增加主频即可解决','逻辑等待环与单纯计算速度不同。'),('完成通知本身会自动解锁M','这不是一般mutex或完成机制的隐含行为。'),('只要M支持优先级继承就不会死锁','优先级继承不消除该资源依赖环。')],
 '应分析锁持有与阻塞等待的依赖，设计在安全边界释放锁或改变完成协议，而非仅扩大超时。','设备停止/恢复路径中的同步等待尤其容易引入此类死锁。',['lock'],4,
 codeBlock='mutex_lock(&M);\nqueue_work(wq, &job);\nwait_for_job_done(); /* worker also takes M */\nmutex_unlock(&M);',language='c')
single(5,'Driver Teardown Producer Stop','卸载流程先释放对象，再取消仍可能引用该对象的异步工作。更合理的总体顺序是什么？',
 ('先阻止新生产/排队，再同步收敛已有使用者，最后释放','要保证所有异步引用都在对象释放前结束。'),
 [('先free，再把指针改NULL即可保护已排队的副本','别处已保存的旧指针不会自动被置空。'),('只取消一次工作而允许中断继续重新排队','生产者仍可制造新的悬空使用。'),('依赖重启很快会清理所有内存','正常卸载正确性不能依赖未定义的下一次重启。')],
 '对象回收需要覆盖生产者、排队任务和当前执行者；具体同步API与允许上下文需按内核版本和子系统核对。','通信驱动热重启时，应验证中断、work与缓冲区的完整停止顺序。',['lock','c'],4)
single(5,'Callback-under-lock Re-entry','服务持有非递归mutex调用客户回调，回调同步重入同一服务再次请求此锁。最合理的设计评审重点是什么？',
 ('识别重入及锁依赖，规定回调契约并调整锁边界','需要兼顾回调期间对象生命周期与状态一致性。'),
 [('默认所有客户回调都不可能重入','除非接口明确约束并验证，否则此假设不成立。'),('只扩大递归栈就能解决等待锁问题','栈容量不解除非递归互斥阻塞。'),('无条件删除全部锁而不检查共享状态','这可能以数据竞争替代死锁。')],
 '回调接口需说明执行上下文、重入能力和锁约束；若释放锁调用外部代码，还需保护对象存活并在返回后重新验证状态。','中间件通知、诊断插件和驱动回调应纳入调用图与锁图审查。',['lock'],4)
single(5,'RT Semaphore Owner Assumption','Linux PREEMPT_RT下，某团队把普通semaphore当作必然带owner优先级继承的mutex使用。关键问题是什么？',
 ('计数信号量没有相同owner语义，不能据此获得预期PI保证','原语的所有者与调度语义需要分别核对。'),
 [('PREEMPT_RT把所有同步原语都变成相同mutex','不同锁类别及语义仍存在。'),('只要初始值为1就自动拥有全部mutex规则','计数值不会改变API的owner模型。'),('PI保证所有阻塞时间都为零','即使支持PI，也不是零阻塞保证。')],
 '选择原语应依据互斥、计数、等待和owner需求；名称类似或计数为1不能代替语义分析。','实时调度故障复盘应把原语类型和内核配置记录在证据中。',['lock'],4)
qid=single(5,'Explicit Interrupt Response Budget','教学单次中断响应模型：最长本地屏蔽60μs，更高优先级ISR阻塞20μs，本handler完成处理30μs，三者串行且无其他干扰。100μs截止期是否满足？',
 ('不满足，模型最坏总响应110μs','60+20+30=110，超过100。'),
 [('满足，因为本handler仅30μs','遗漏进入handler前的延迟。'),('满足，因为只需取三个时间的最大值60μs','题设明确串行，应相加。'),('只要平均响应小于100μs就满足此最坏约束','平均值不能代替题设的最坏截止期。')],
 '按本教学依赖模型最坏响应为110μs，需减少阻塞或调整经过评审的预算；真实系统还需纳入适用干扰源。','实时验收应区分处理执行时间与从事件到结果的总响应。',['lock'])
check(qid,{'masked_us':60,'higher_isr_us':20,'handler_us':30},'masked_us+higher_isr_us+handler_us',110,'明确题设串行响应路径，单位μs。')

multiple(5,'Shared Object Lifetime Review','一个无锁读取指针可在另一线程撤销并回收。评审需要覆盖哪些？',[
 ('读者是否能保证整个访问期间对象仍存活',True,'原子读到指针不自动延长对象存储期。'),('发布、撤销与回收之间的同步协议',True,'需要避免读者使用已回收对象。'),('只把指针读取改成一次atomic load就宣布生命周期安全',False,'原子性与对象回收是不同维度。'),('根据地址数值未变化判断一定是原对象',False,'地址可被重用，需考虑身份与ABA等问题。')],
 '共享对象协议需同时保证发布可见性和读者生命周期，不能只解决一次指针加载的原子性。','异步会话对象重启、断连和重连测试应覆盖回收窗口。',['barrier','c'])
multiple(5,'Error Cleanup Control Flow','资源R1成功获取后R2失败，函数有多个goto/return出口。哪些证据可支持清理正确？',[
 ('每个出口对应已获得资源的精确集合',True,'资源获取部分成功时，清理集合也应精确。'),('释放顺序符合依赖且不会重复释放',True,'退出路径需满足对象依赖与一次性释放。'),('错误标签名字含cleanup就不必再读路径',False,'名称不能证明实际控制流覆盖。'),('只测试成功返回路径',False,'这无法验证失败或取消清理。')],
 '应基于控制流和资源状态审查清理，而不是仅查是否存在cleanup标签；可用故障注入逐步验证部分成功。','BSP初始化故障应能安全回退而不污染下次重试。',['c'])
multiple(5,'Atomic Counter versus Aggregate Snapshot','两个atomic计数分别表示sent和acknowledged。消费者先后读取它们，有时得到不同时刻的组合。哪些判断合理？',[
 ('每次读取原子不等于多字段一致快照',True,'多个操作仍可能与并发更新交错。'),('若业务需要同一时点一致性，需额外快照协议',True,'可选择锁、版本化重试等适用方案。'),('给两个变量都使用atomic就形成自动事务',False,'单变量原子操作不提供任意多变量事务。'),('组合异常一定意味着硬件内存损坏',False,'合法交错也可产生跨时点组合。')],
 '应先定义业务不变量需要的观察一致性，再选择同步粒度，不能由原子变量数量推断整体原子性。','性能统计与故障判据若使用相关字段，应验证采样一致性。',['barrier'])
multiple(5,'Lock Scope in Interrupt Paths','同一共享对象由任务和硬中断使用。选择Linux锁方案时应确认哪些？',[
 ('各路径的上下文和是否允许睡眠',True,'锁的阻塞特性必须符合调用上下文。'),('是否可能同CPU中断重入或跨CPU并发',True,'局部与全局并发需要区分。'),('只按变量字节数决定使用mutex或spinlock',False,'大小不能决定上下文与重入约束。'),('忽略PREEMPT_RT配置差异',False,'部分原语语义随配置变化，需要核对实际内核。')],
 '锁选择需要同时看上下文、重入、CPU范围和内核配置；无法用一个通用名称替代完整约束。','中断驱动从普通内核迁移到RT配置时需重新核对临界区假设。',['lock'])
multiple(5,'Reproduction without Logging Bias','加入日志后竞态频率下降。哪些验证方式更能支持根因定位？',[
 ('记录日志负载变化并进行受控对照',True,'日志改变时序，应作为实验变量。'),('针对候选共享路径注入可重复调度窗口',True,'可验证假设而非依赖偶发重现。'),('把故障消失视为已完成修复',False,'可能只是竞争窗口被掩盖。'),('同时改十处同步逻辑且不保留版本',False,'无法区分何种变化改变结果。')],
 '应通过假设、控制变量和可区分证据定位同步缺口；观测工具本身也是系统负载的一部分。','源码修复应说明消除了哪一个非法交错，而不只是降低故障概率。',['barrier','lock'])
multiple(5,'API versus Runtime ABI Evidence','两个模块函数声明相同，却在连接后传递结构体时崩溃。哪些检查直接相关？',[
 ('编译器/ABI、对齐和结构体布局约定',True,'二进制调用和对象布局依赖具体ABI。'),('调用约定、位宽和所用头文件基线',True,'一致声明的表面检查不能替代实际构建关联。'),('仅比较源文件中的函数名称',False,'名字一致不证明参数传递和布局兼容。'),('改日志等级即可证明兼容',False,'日志等级不提供ABI证据。')],
 'ABI故障应核对实际构建输入和二进制约定，必要时通过边界序列化避免直接共享本机对象。','供应商预编译库更新时应把头文件和编译选项纳入版本验收。',['c'])

boolean(5,'IRQ Disabled Is Global Lock','在多核Linux中，仅关闭本核中断即可自动排除另一个CPU上的任务对共享内存的写入。',False,
 '本地中断状态只控制本CPU相关路径，不是跨CPU互斥。要分析所有访问者并使用适用同步。','多核迁移时不能继承未经检查的单核临界区假设。',['lock'])
boolean(5,'PI Does Not Break Dependency Cycles','即使锁支持优先级继承，两个线程按相反次序各持一把锁再等待对方，也仍可能死锁。',True,
 'PI缓解特定优先级反转，但不消除循环资源等待；需要正确锁顺序或其他死锁避免协议。','实时问题分析应区分调度延迟与资源依赖环。',['lock'])
boolean(5,'Completion Is Not Data Copy','等待异步完成通知成功，不代表通知机制自动复制或永久保留了被通知对象的全部数据。',True,
 '完成通知与数据所有权/存储生命周期是不同契约，仍需明确有效数据所在位置及可用时长。','回调返回后才读取短期缓冲区的代码应接受生命周期审查。',['c','lock'])
boolean(5,'Average Load and Timing Bound','某CPU长期平均利用率只有30%，因此任何情况下都能证明所有硬实时任务满足截止期。',False,
 '平均利用率不能覆盖突发干扰、非抢占区、阻塞和最坏执行时间，需要按任务与资源模型验证时限。','实时验收应围绕边界条件和具体截止期，而非只看平均仪表盘。',['lock'])

# ch07 — API/protocol boundaries and reproducible bus evidence.
single(7,'SocketCAN Exact Standard Filter','Linux CAN_RAW过滤器设置can_id=0x321、can_mask=CAN_SFF_MASK，却意外收到低11位为0x321的扩展帧。应优先怎样修正“只接收标准数据帧0x321”的条件？',
 ('在mask中同时比较CAN_EFF_FLAG、CAN_RTR_FLAG和CAN_SFF_MASK','只有被mask覆盖的标志位才参与匹配，目标can_id中相应标志为0。'),
 [('把CAN_SFF_MASK再写一次到can_id','重复数值不增加对格式标志的约束。'),('把接收缓存从8字节改成64字节','缓存大小不决定过滤器是否比较EFF/RTR。'),('仅提高该ID的发送优先级','仲裁优先级不改变本地过滤语义。')],
 'SocketCAN的can_id包含格式标志。精确标准数据帧匹配需同时约束11位ID、EFF和RTR，不能只比较低11位。','移植CAN适配层时，过滤验收应加入标准/扩展同低位和远程帧反例。',['can'],4,
 codeBlock='filter.can_id = 0x321;\nfilter.can_mask = CAN_SFF_MASK; /* missing format constraints */',language='c')
single(7,'SocketCAN Filter Set Composition','Linux CAN_RAW同时安装两个过滤器，分别匹配0x100和0x200。工程师预期报文必须同时满足二者，实际两类都收到。最合理解释是什么？',
 ('默认多过滤器按OR组合；需要AND语义时要核查CAN_RAW_JOIN_FILTERS','默认匹配任一过滤器即可通过，不等于逐项求交。'),
 [('过滤器默认按AND，因此一定是物理层反射','现象可由已知默认OR语义解释。'),('所有RAW过滤器只能安装一个','SocketCAN支持过滤器数组。'),('所有ID先被相加得到0x300再过滤','过滤器列表不按ID相加工作。')],
 '应把过滤器组合关系作为接口契约，尤其是包含反向过滤条件时。使用JOIN前也应验证交集是否本来为空。','黑白名单转换为SocketCAN规则时，应使用正例和反例验证集合语义。',['can'])
single(7,'CAN FD Container Discrimination','已启用CAN_RAW_FD_FRAMES，接收缓冲区是struct canfd_frame。某次read返回CAN_MTU且payload长度为8。应按哪种依据解释此报文容器？',
 ('按返回字节数视为Classical CAN容器，不能只凭8字节payload判成FD','CAN_MTU与CANFD_MTU区分内核交付的结构大小，短载荷也可能存在于FD帧。'),
 [('缓冲区声明为canfd_frame，所以每次一定是FD','大缓冲区可承接两种报文，不决定返回类型。'),('只要payload为8字节就一定是FD','载荷长度不是两种容器的唯一判据。'),('两种结构字段相近，所以可以忽略read返回值','忽略返回值会丢失布局有效性和类型信息。')],
 '混合接收应检查系统调用结果，并按CAN_MTU/CANFD_MTU处理有效字段；不能把缓冲区容量误作实际报文类别。','CAN FD升级时应用层常需同时接收旧CAN和FD流量。',['can'],4)
single(7,'CAN FD Socket Opt-in','同一FD接口上抓包工具能看到FD帧，新建CAN_RAW socket却只处理经典帧。代码未设置CAN_RAW_FD_FRAMES。首先应补充什么证据与配置？',
 ('核查socket的FD选项、setsockopt返回值和接口FD能力/MTU','FD帧接收默认关闭，且socket选项与底层接口能力都要成立。'),
 [('仅把data数组扩展到64字节便宣布支持FD','本机缓冲区容量不自动改变socket模式或硬件能力。'),('提高CAN标识符数值即可允许FD','ID数值不控制FD socket能力。'),('只改DBC单位，不核查传输层','信号单位不影响内核FD开关。')],
 '应分别核查应用容器、socket能力和接口能力，并保留失败返回；“设备支持”不等于每个socket都已启用。','为经典CAN程序增加FD支持时，应包含运行时能力检测和混合帧测试。',['can'])
single(7,'SocketCAN Error Subscription Evidence','应用记录里没有CAN error message frame，工程师据此断言整个测试没有总线错误。其RAW socket未设置CAN_RAW_ERR_FILTER。最主要问题是什么？',
 ('错误消息接收默认关闭，观测缺失不能直接证明错误没有发生','应核对错误订阅、驱动计数和独立测量。'),
 [('没有错误消息就证明所有ECU的TEC都为0','本地订阅不能观测全部控制器内部计数。'),('普通数据ID过滤规则自动订阅所有错误','错误消息有专门的订阅机制。'),('只有DBC加载失败才会影响错误消息','DBC不是内核错误消息开关。')],
 '证据链必须覆盖生成、订阅和读取。应明确收集的是控制器错误、内核错误消息还是应用超时，三者不能互相替代。','诊断日志设计应在故障注入前验证错误路径确实可见。',['can'],4)
single(7,'SocketCAN Parallel Consumers','同一Linux接口上诊断程序和记录程序各有一个RAW socket，均匹配同一接收ID。有人认为记录程序会把诊断程序的帧“先读走”。哪项正确？',
 ('匹配帧可分别交付给两个socket；应分别检查各自队列和读取路径','SocketCAN允许多个订阅者，不是共享一个只能取一次的应用队列。'),
 [('两程序必然轮流各收到一半','没有这种默认轮流消费协议。'),('必须把两个socket绑定到不同ID才可共存','同接口同ID的多个订阅者是受支持用法。'),('第二个socket只能在第一个关闭后打开','不属于SocketCAN的独占字符设备模型。')],
 '多socket订阅与同一socket由多个线程竞争读取是不同结构；分析丢帧时应画出实际队列边界。','并行运行诊断与总线记录工具时，不能仅凭读取先后推断帧被抢走。',['can'])
single(7,'All-interface Receive Attribution','一个RAW socket绑定ifindex=0，同时监听can0与can1，两条总线上都有ID0x155。怎样可靠区分每帧来源？',
 ('使用recvfrom返回的sockaddr_can接口索引并映射到接口名','绑定所有接口后，来源接口是独立于CAN ID的必要信息。'),
 [('只用CAN ID即可唯一定位物理总线','不同总线允许出现相同ID。'),('以线程运行在哪个CPU判断来源','调度CPU不是网络接口标识。'),('按数据字节较大的判定来自can1','载荷没有这种通用来源编码。')],
 '采集多总线数据应保留通道身份、时间与帧格式，不能在合并日志时只保留ID和数据。','网关输入输出对照实验需避免把不同通道的同ID帧误认为重复。',['can'])
single(7,'Transmit Queue versus Wire Time','教学CAN发送器在t=0把帧成功交给软件发送队列，独立总线分析仪在t=8ms才看到它。仅凭入队成功最能证明什么？',
 ('该层接受了发送请求，不能把t=0直接当成总线起始时刻','仲裁、排队和驱动调度都可把入队与线上发送分开。'),
 [('该帧一定在t=0已经在总线上开始','软件排队时间不是自动的物理发送时间戳。'),('对端应用一定在t=0完成处理','本地入队不证明远端应用完成。'),('8ms差值只能是分析仪损坏','在无其他证据前不能排除合法排队/仲裁延迟。')],
 '应明确时间戳所处层级，结合适用的驱动发送完成证据和总线测量划分延迟；本题不规定任何OEM的发送截止期。','发送延迟测试应把API接受、驱动完成和线上SOF作为不同事件。',['can'],4)
qid=single(7,'Clock-tree Change and CAN Timing','教学控制器实际位率=fCAN/(BRP×总TQ)。原fCAN=40MHz、BRP=5、每位16TQ；软件升级使fCAN变为80MHz而其他参数未变。新实际位率是多少？',
 ('1Mbit/s，需核对时钟树而非只看原配置标签','80MHz/(5×16)=1MHz，比原500kbit/s翻倍。'),
 [('500kbit/s，因BRP和TQ未改','遗漏实际外设输入时钟变化。'),('2Mbit/s，因只需80MHz除40','忽略BRP与总TQ的乘积。'),('250kbit/s，因时钟翻倍会使位率减半','在题设模型中位率与时钟成正比。')],
 '计算以题设BRP已为实际分频值而非寄存器编码为前提。外设时钟是波特率配置的一部分，升级后应验证实际时钟和线上位宽。','时钟树改动可能在CAN配置文件完全相同时破坏通信。',['can'])
check(qid,{'clock_hz':80000000,'brp':5,'tq_per_bit':16},'clock_hz/(brp*tq_per_bit)',1000000,'题设给定实际分频值，总TQ已含全部位段，输出bit/s。')
qid=single(7,'LIN Enhanced Checksum Vector','教学LIN帧配置增强型校验和：PID=0x92，数据0x10、0x20。按包含PID的带回卷进位求和再逐位取反，本例无进位，校验和应为多少？',
 ('0x3D','0x92+0x10+0x20=0xC2，取反为0x3D。'),
 [('0xCF','这是只对0x10、0x20求和的经典校验和。'),('0xC2','这是和而非反码校验和。'),('0x6D','这使用了不含校验位的ID 0x12，题设要求包含PID 0x92。')],
 '增强型包含完整PID而非只含6位ID。经典型只包含数据；本题显式配置增强型，不把所有LIN帧一概视为增强型。','校验模式错误会使PID和数据都正常的帧仍在接收端被拒绝。',['lin'])
check(qid,{'pid':146,'data0':16,'data1':32},'255-(pid+data0+data1)',61,'输入为十进制表示的0x92、0x10、0x20，和194小于256，本例无需回卷进位；61=0x3D。')

multiple(7,'CAN FD Phase-specific Isolation','经典CAN可靠，而同线束上的FD帧只在启用BRS后大量失败。哪些检查能直接区分候选故障？',[
 ('分别核查nominal和data phase实际时序配置',True,'两个相位可用不同位率，不能只验证仲裁相位。'),('验证收发器、拓扑和测量链在数据相位速率下的适用性',True,'数据相位提高速率可能暴露原先不明显的物理边界。'),('仅以经典CAN通过就排除所有物理层问题',False,'较低速率通过不能证明更高速率具有足够裕量。'),('仅把信号的物理单位从V改为mV',False,'DBC单位改变不修复位级传输。')],
 '应围绕“只在BRS后失败”设置受控变量：数据位率、采样时序、拓扑和端点能力，并保留错误发生阶段的证据。','FD迁移验收需验证两个相位及真实安装线束的裕量。',['can'])
multiple(7,'Receive-gap Layer Localization','应用日志出现序号间隙，独立总线记录仪仍看到连续帧。哪些后续证据有助于定位接收链？',[
 ('同一时间窗内的驱动/接口接收丢弃统计',True,'可把线上已存在与主机未交付分开。'),('应用socket队列容量、读取周期和高负载阻塞',True,'本地缓冲和调度可能造成后续丢失或延迟。'),('不核对采集通道和过滤规则就判发送端漏发',False,'题设已有连续线上帧，且必须对齐观测对象。'),('只增大应用允许的超时时间就宣称不再丢帧',False,'改变判据不恢复遗漏数据。')],
 '先确认时间、通道、ID和序号一致，再逐层定位丢失；线上连续性与应用交付连续性需要分别证明。','高负载数据采集应同时记录质量计数，而非只输出成功接收的帧。',['can'],4)
multiple(7,'Payload Layout Is an Application Contract','两个ECU均能正确接收同一CAN ID，但解析结构体后字段不一致。哪些检查相关？',[
 ('网络定义的字节序、位布局、长度与版本',True,'CAN本身不赋予载荷通用字节序或业务布局。'),('代码是否把本机带padding结构体直接覆盖到payload',True,'本机ABI布局未必等于网络契约。'),('只确认两端CAN仲裁ID相同就认定载荷语义一致',False,'ID相同不证明软件使用同一布局。'),('用接收ACK存在替代字段向量比对',False,'链路确认不验证业务解码。')],
 '应按显式网络契约编码/解码，并用已知原始字节向量逐字段核验；本机结构体可读性不等于跨平台线格式。','更换CPU、编译器或信号数据库时应重跑载荷兼容验证。',['can','c'])
multiple(7,'LIN Checksum Carry Validation','LIN校验函数在数据较小时都通过，数据和超过255时失败。哪些测试与代码检查能验证根因？',[
 ('使用会产生进位的独立向量核验带回卷进位加法',True,'只用小数值无法覆盖校验和的进位规则。'),('分开验证经典型与增强型是否包含PID',True,'模式与进位是两个独立维度，应分别覆盖。'),('把算术和简单截断为低8位就等同回卷进位',False,'丢弃carry与把carry加回低位不相同。'),('从发送函数复制同一算法作唯一测试预期',False,'实现与预期可能共享同一缺陷。')],
 '应使用独立计算路径覆盖进位、模式和边界数据，避免两个同错的端点相互证明正确。','LIN移植中有符号char和整数提升也应按实际实现检查。',['lin','c'])
multiple(7,'Timestamp Event Definition','比较两个CAN采集程序的接收延迟，哪些条件需要明确？',[
 ('时间戳代表内核接收还是应用读取/打印事件',True,'不同事件间本就可能存在队列与调度延迟。'),('时钟基准、同步误差和跨接口通道身份',True,'未对齐时间和来源无法可靠比较。'),('每行日志打印在同一秒就证明微秒级顺序相同',False,'显示精度可能隐藏时间差。'),('只凭日志先后顺序推断所有线上仲裁顺序',False,'应用输出还受缓存、调度和合并影响。')],
 '测量前应定义事件与时钟，再选择相应时间戳机制；不要把观测管线的顺序直接当作物理总线顺序。','跨ECU端到端延迟验证应保留时间戳含义与误差预算。',['can'])
multiple(7,'Multi-interface Filter Deployment','同一过滤规则要部署到不同Linux CAN接口，哪些集成检查可避免“规则正确但采集错误”？',[
 ('检查bind实际接口索引及接口是否为目标通道',True,'过滤规则与绑定通道是不同配置。'),('检查setsockopt/bind返回值并验证正反例',True,'配置请求失败不能视为已生效。'),('仅在配置文件写上can0就忽略运行时接口映射',False,'实际名称和索引仍可能与目标不一致。'),('把接收不到帧全部归因为CAN ID优先级低',False,'优先级不能解释所有绑定、过滤与订阅问题。')],
 '集成验证需覆盖配置内容、API成功与实际流量结果；三个层级的证据要能对应。','多CAN控制器板卡更新设备命名后，旧采集配置可能指向错误总线。',['can'])

boolean(7,'CAN Identifier Flags in Raw Storage','在SocketCAN中，canid_t虽然是32位存储，但把其所有32位直接当成纯29位扩展标识符参与业务比较，会混入EFF/RTR/ERR等标志信息。',True,
 'can_id同时承载ID与标志，应依据帧类型掩码取得有效标识符，分别处理格式和错误状态。','跨平台转换适配层应测试标志位与有效ID的拆分。',['can'])
boolean(7,'Classical Receive and FD Flags','用struct canfd_frame缓冲接收且read返回CAN_MTU时，可以不经区分就把flags解释为有效的CAN FD BRS/ESI信息。',False,
 '在混合容器用法中，应先用返回大小判定结构类型；经典帧并未提供有效FD flags语义。','解析器不可因为缓冲区足够大就读取本次报文未定义的字段。',['can'])
boolean(7,'LIN Additive Checksum Coverage','教学经典LIN校验只看数据和：若两个数据字节分别+1和-1且不越界，校验和可能保持不变，因此校验通过不能证明载荷完全未变。',True,
 '相反改变量会抵消求和结果，校验有检测能力边界；不能把一次校验成功扩大为任意错误都可检出的保证。','故障注入应覆盖协议校验不能检测的业务失真，并按需求补充端到端保护。',['lin'],4)
boolean(7,'CAN FD Nominal-phase Timing','某FD网络保持nominal位率不变，仅提高BRS后的data位率，就能证明仲裁阶段本身耗时一定按相同比例缩短。',False,
 '两相位的位率不同，数据相位提速不能直接改变未改动的nominal阶段位时间；总帧时长也不能简单按数据位率成比例换算。','吞吐预算应按实际帧各阶段建立模型并纳入填充和仲裁。',['can'])

# ch11 — CanNm configuration, state evidence and explicit teaching timing models.
single(11,'NM Timer Service Stall','教学NM超时实现每次MainFunction固定减10ms，任务原设计每10ms调用一次；负载下有一段50ms仅执行一次，且不补偿真实经过时间。最大风险是什么？',
 ('软件计时会少算已过去的时间，超时行为可能比墙钟要求更晚','调用次数计时依赖调用周期契约，漏调用不等于时间停住。'),
 [('所有超时一定提前50ms发生','题设实现少减时间，不支持该推断。'),('只要配置值是500ms就绝不会受任务周期影响','常量单位不能保证调度实现符合假设。'),('只需扩大NM数据长度就能恢复计时','载荷长度不修复主函数调度与时间模型。')],
 '这是明确教学实现模型，不能代指所有AUTOSAR供应商实现。应验证主函数实际调度、计时方式和系统允许的抖动。','高CPU负载下休眠延迟应同时检查NM状态和主函数时间证据。',['nm'],4)
single(11,'Network-request Ownership Adapter','项目适配层把A、B两个业务用户映射到一个CanNm通道。A结束时直接调用NetworkRelease，而B仍有有效需求。核心设计问题是什么？',
 ('适配层没有正确聚合多个用户的有效需求','单通道释放应依据适用的请求聚合契约，而非任一用户先结束。'),
 [('CanNm必须自动知道所有未传给它的应用需求','底层接口不会凭空识别适配层内部用户状态。'),('将所有业务超时改大就建立了请求所有权','超时数值不等于请求聚合与释放规则。'),('只要B还发业务CAN帧就保证底层请求状态为requested','业务流量不能代替明确的NM请求接口契约。')],
 '应在负责用户聚合的层维护请求集合或受控引用，验证重复请求、取消和失败清理；本题不规定ComM与应用的具体项目分层。','诊断与OTA同时使用网络时，结束顺序不应造成另一用户提前失去通信。',['nm'],4)
single(11,'Passive NM against Active-send Requirement','ECU明确配置CanNmPassiveModeEnabled=TRUE，却被要求主动周期发送NM以保活网络。首要结论是什么？',
 ('需求与被动模式职责存在冲突，应先核对变体配置和系统角色','被动NM不承担正常主动NM发送，不能只把发送周期改短解决。'),
 [('把CanNmMsgCycleTime改为0即可使被动模式自动变主动','周期值不改变被动角色语义。'),('被动模式意味着CAN控制器物理收发器一定断电','软件NM角色不能直接推出硬件电源状态。'),('必须让应用连续发送任意ID取代NM','业务帧不能作为未评审的NM协议替代。')],
 '角色、变体与通信需求应先一致，再调具体计时参数；被动模式不是低频主动模式。','网关或监听ECU导入通用配置时，应核对其是否有主动保持网络的责任。',['nm'])
single(11,'NM Wire Trace versus Accepted Receive','线上看到周期NM帧，但本ECU的CanNm超时仍到期。下层日志显示帧没有走到本通道有效RxIndication。最合理的下一步是什么？',
 ('追踪接收路由、PDU映射及适用过滤，区分线上帧与NM模块接受事件','NM计时依据其接收处理路径，线上存在不等于目标模块已接受。'),
 [('仅看到分析仪帧就证明CanNm超时实现一定错误','接收路径尚有未验证环节。'),('直接把所有NM超时禁止掉作为根因修复','这会移除判据，不能修复路由。'),('只增加应用图标刷新频率','UI刷新不改变下层PDU交付。')],
 '应让线上通道/ID、CanIf/PduR相关映射和NM句柄在同一证据链内对应；具体过滤是否刷新计时须按实际配置与版本核查。','系统集成中“有包但模块没收到”需要在交付边界逐层取证。',['nm'],4)
single(11,'NM Channel-handle Misrouting','教学双CAN系统中，诊断需求实际在CAN-B；日志却显示适配层向CAN-A对应nmChannelHandle发NetworkRequest。应先修复什么？',
 ('业务网络到NM通道句柄的映射，并验证每条调用链','请求错误通道无法证明目标CAN-B已被请求。'),
 [('同时给两条总线无限保活就视为映射正确','这掩盖错误并改变系统功耗行为。'),('只把CAN-B业务ID减小','仲裁ID优先级不能修复句柄路由。'),('把CAN-A的Node ID复制给CAN-B就能改路由','节点标识与API通道句柄不是同一映射。')],
 '多网络项目应明确区分物理通道、NM通道、网络用户和PDU标识，并用端到端测试验证映射。','双总线ECU的某一通道无法保持唤醒时，不应只调目标总线计时。',['nm'])
qid=single(11,'NM Configuration Unit Conversion','教学生成器输入超时0.5s，底层配置表用10ms tick整数，且要求精确表示。本例应生成多少tick？',
 ('50tick','0.5秒=500ms，除以10ms为50。'),
 [('5tick','把0.5秒误换成50ms。'),('500tick','把毫秒数直接当tick数，放大十倍。'),('0.5tick','忽略生成器与底层单位不同。')],
 '本题tick制是项目明确约定，不代表AUTOSAR所有生成器的单位。应在生成边界进行单位与范围验证，并用实际状态转移时间交叉核对。','供应商工具迁移时，单位误解可能同时影响整个变体的所有超时。',['nm'])
check(qid,{'timeout_s':.5,'tick_ms':10},'timeout_s*1000/tick_ms',50,'教学生成器单位从s转换为10ms/tick，结果整数tick。')
single(11,'Immediate NM Burst Entry Conditions','AUTOSAR CanNm R22-11中，主动NetworkRequest使节点从Bus-Sleep进入Repeat Message，且CanNmImmediateNmTransmissions>0。验证首次NM发送节拍时应优先核查哪组参数？',
 ('立即发送次数及CanNmImmediateNmCycleTime，并核对主动进入原因','该条件使用立即NM发送序列，不能只套用普通周期和offset。'),
 [('只使用CanNmMsgCycleOffset并忽略立即发送配置','该主动进入条件下offset不按普通情况应用。'),('只看应用业务帧周期','业务帧周期不是NM立即发送参数。'),('只看Node ID数值大小','节点标识不直接定义该发送节拍。')],
 '立即NM序列有明确进入原因和配置条件；不能把所有进入Repeat Message的路径都视为相同节拍。','对主动/被动唤醒进行时序对比时，应记录状态进入原因和变体配置。',['nm'],4)
qid=single(11,'Main-function Quantized Transition','教学NM主函数在0、10、20、30、40ms运行，只在调用时检查绝对超时；某计时器在35ms到期，无其他事件。首次处理到期的时刻是哪一个？',
 ('40ms','35ms后的首次检查点为40ms。'),
 [('35ms','该实现没有35ms的独立执行点。'),('30ms','早于到期，不能据此处理超时。'),('50ms','在无额外延迟前提下40ms已经检查到期。')],
 '这是明确定义的教学轮询模型。实际AUTOSAR集成需核对主函数周期、调度抖动和允许的状态转换时限，配置常量不等于观察到的精确边沿。','状态日志应能解释量化到主函数调用点的时间偏差。',['nm'])
check(qid,{'deadline_ms':35,'period_ms':10},'ceil(deadline_ms/period_ms)*period_ms',40,'调用网格从0ms起且仅在网格检查；向上取整到下一调用点。')
qid=single(11,'Two-stage NM Silence Budget','教学CanNm简化模型：网络已released，最后一次有效NM在t=120ms重置Timeout=500ms；超时后进入PBS并等待200ms，StayInPbs关闭，无再请求/接收/额外抖动。最早Bus-Sleep时刻？',
 ('t=820ms','120+500+200=820，包含两段顺序等待。'),
 [('t=620ms','只计算第一段NM timeout，遗漏PBS等待。'),('t=700ms','把最后有效NM时刻120ms丢掉，错误地从0起算。'),('t=320ms','只计算PBS等待，遗漏timeout阶段。')],
 '该数值依赖题设released、无新事件及StayInPbs关闭等前提。真实实现还需考虑主函数量化、其他状态路径和配置。','网络静默到睡眠的验收应明确起算事件，不能从任意抓包开始点计时。',['nm'])
check(qid,{'last_nm_ms':120,'timeout_ms':500,'pbs_ms':200},'last_nm_ms+timeout_ms+pbs_ms',820,'题设明确两段等待串行、无其他状态或调度延迟，输出绝对时刻ms。')
single(11,'Configured CBV Byte Decoding','教学CanNm配置明确CBV位于byte0、Node ID位于byte1；收到起始字节[0x11,0x35,...]。按R22-11 CBV定义，哪项解释正确？',
 ('CBV的Repeat Message Request与Active Wakeup位均为1，Node ID为0x35','0x11的bit0和bit4置位，且应按给定字节位置解码。'),
 [('Node ID为0x11、CBV为0x35','颠倒了题设明确配置的位置。'),('只有Repeat Message Request置位，Active Wakeup为0','遗漏0x11的bit4。'),('CBV=0x11说明payload的所有PNC位都请求','CBV标志不能代替PN信息位图。')],
 '应先查字节布局，再按目标标准版本解码位意义；Node ID、CBV与PN位图不能混读。','网络管理抓包模板应随配置导出，而非假定所有ECU都使用同一字节顺序。',['nm'])

multiple(11,'Stay-in-PBS Configuration Review','两个变体只有CanNmStayInPbsEnabled不同，测试希望二者都在WaitBusSleepTime后自动进入Bus-Sleep。哪些评审结论正确？',[
 ('应先核对启用StayInPbs的变体是否适用自动定时退出PBS预期',True,'该开关会改变PBS停留行为，不能共用无条件预期。'),('测试用例需记录变体配置及允许的退出触发',True,'状态期望需能追溯到实际配置。'),('所有变体都必然按同一WaitBusSleepTime自动离开PBS',False,'忽略StayInPbs条件使预期不成立。'),('只要改状态显示文字就能完成行为适配',False,'显示名称不能改变底层状态转换。')],
 '变体测试必须把行为开关纳入前提，不应从同名状态推断相同退出条件。','整车统一休眠报告应标明ECU是否启用留在PBS的特殊策略。',['nm'])
multiple(11,'NM Receive Acceptance Fault Injection','要验证“无效输入不会误保持NM活动”，哪些测试设计有价值？',[
 ('按实际配置注入错误通道/PDU映射并观察是否进入目标接收路径',True,'路由边界可区分线上活动与模块有效接收。'),('分别记录线上帧、有效RxIndication及计时器重装事件',True,'可以定位输入在哪一层被接受或丢弃。'),('不区分无效与有效，只持续发送任意CAN帧',False,'无法验证NM输入接受边界。'),('看到接收日志字符串就省略句柄和长度记录',False,'缺少上下文可能把其他PDU误当目标NM。')],
 '故障注入应依据实际标准版本、过滤与PDU配置定义无效输入；不能臆定任意CRC正确的CAN帧都会重置NM超时。','路由与长度边界测试能发现错误帧延长网络唤醒的问题。',['nm'],4)
multiple(11,'Partial-network Configuration Cross-check','PN启用后，A与B对相同PNC业务的唤醒范围不一致。哪些证据应共同检查？',[
 ('各变体PN信息offset/length和bit到PNC的映射',True,'相同字节可因配置不同对应不同PNC语义。'),('通道相关过滤掩码与实际收到的PN信息向量',True,'节点相关性由配置和数据共同决定。'),('只比较两个ECU的Node ID是否相同',False,'节点标识不证明PN映射相同。'),('把CBV的PN相关标志当成全部PNC位图',False,'存在标志与具体请求信息是不同内容。')],
 '应以同一需求到两端生成配置和报文向量建立可追溯关系，再区分预期选择性行为与映射错误。','PNC变体扩展时应加入跨ECU相同原始PN向量的对照。',['nm'],4)
multiple(11,'Coordinated Shutdown Dependency Trace','教学网关只有当A、B两个相关网络满足各自释放条件且协调许可成立才允许关闭共用电源。A已Bus-Sleep但B仍被请求。哪些结论成立？',[
 ('A单通道状态不足以证明共用电源可以关闭',True,'题设有跨网络依赖，需满足全部门限。'),('应记录B的请求者和协调许可等阻塞原因',True,'可解释为什么A已休眠而整机未关电。'),('直接用A的Bus-Sleep回调无条件切共用电源',False,'违反题设B仍需通信的依赖。'),('把两个网络状态名改成一致就能消除依赖',False,'命名不改变实际请求与硬件共享关系。')],
 '题设是显式项目电源依赖模型，协调策略需按系统设计落实；单通道NM状态不能替代所有共享资源条件。','多总线ECU的电源门控需防止一个网络先睡导致另一个网络被强制中断。',['nm'],4)
multiple(11,'NM Timing Robustness Evidence','NM超时配置在台架标称时钟下正常，极端负载或时钟偏差时偶发提前/延后睡眠。哪些验证有针对性？',[
 ('测量主函数实际周期、最长调度间隔及计时基准误差',True,'这些因素影响实际超时和接收处理时序。'),('对齐双方发送周期、容差和接收时刻，验证裕量',True,'周期常量相容仍需覆盖偏差与抖动。'),('只重复读取配置文件中相同的超时值',False,'静态值不能证明运行时计时符合假设。'),('把所有超时调到无限大便证明原需求满足',False,'改变需求行为不能代替边界验证。')],
 '时间验证应同时看配置、运行时调度和跨节点容差，而不是只比较标称数字。','部分网络周期与恢复计时尤其需留出可解释的调度容差。',['nm'])
multiple(11,'NM Request Return and Peer Evidence','本ECU的NM请求API返回成功。若要证明另一ECU已接受请求并持续提供业务通信，哪些额外证据合理？',[
 ('本地NM实际发送及目标ECU相应状态/接收证据',True,'成功接收本地服务请求并不自动证明远端状态。'),('目标业务的可用性与响应时限验证',True,'NM参与与业务就绪仍需依据相应需求取证。'),('把本地API成功等同于远端应用已完成所有初始化',False,'接口返回不提供如此广泛的端到端保证。'),('只看本地函数耗时很短就认定网络更可靠',False,'本地执行耗时不是远端接受或服务可用证据。')],
 '应把本地请求、协议发送、远端接受和业务服务区分为可观测事件，再按需求定义成功条件。','网络保活集成验收需要端到端证据，而非仅看API返回码。',['nm'],4)

boolean(11,'Passive-startup in Network Mode','按AUTOSAR CanNm R22-11，在Network Mode中调用CanNm_PassiveStartUp，不应无条件当作再次进入Repeat Message的通用重启命令；该情形接口返回E_NOT_OK。',True,
 '该服务有状态适用范围，Network Mode内的被动启动请求不按通用重复启动命令执行，应使用符合当前状态与配置的服务。','恢复逻辑应检查返回值，并避免把不同NM服务当成可互换的复位接口。',['nm'])
boolean(11,'PBS Timeout without Configuration Preconditions','只要状态名叫Prepare Bus-Sleep，就可不检查CanNmStayInPbsEnabled和状态事件，断言WaitBusSleepTime后必然自动进入Bus-Sleep。',False,
 '该推断缺少配置与事件前提；StayInPbs特性会影响自动退出，新的请求等事件也可能改变路径。','状态名不能代替具体版本、配置和触发条件。',['nm'])
boolean(11,'Repeat Request Bit and Transmission Evidence','即使CanNm_RepeatMessageRequest返回成功，也不能仅凭该返回值断言目标节点已在总线上接收包含Repeat Message Request位的NM PDU。',True,
 '服务接受、后续NM PDU携带标志、实际传输与对端接受是不同事件，应分别取证。','测试应捕获相应配置与发送的CBV，再检查目标节点行为。',['nm'])
boolean(11,'NM Silence and Full Communication Quiescence','教学系统关闭共用CAN电源前要求“所有发送源停止且队列清空”。仅证明CanNm不再发送NM PDU，就足以证明所有应用发送队列已清空。',False,
 'NM PDU发送控制与其他通信源/队列是不同范围，题设的全局关闭条件还需独立验证。','共享通信资源释放应覆盖业务、诊断和底层待发送数据等适用来源。',['nm'])

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(ROOT))
    from backend.bank import parse_bank
    assert COUNTS=={4:20,5:20,7:20,11:20},COUNTS
    bank={'version':'1.2.0','questions':BANK}
    parse_bank(bank)
    target=ROOT/'staging'/'r03-power-can.json';target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    target.with_name('r03-power-can-checks.json').write_text(json.dumps({'checks':CHECKS},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'questions':len(BANK),'byChapter':COUNTS,'numericChecks':len(CHECKS)},ensure_ascii=False))
