"""Individually authored first-batch questions, chapters 01–07. Run to regenerate JSON."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bank_io import merge_batch

ROOT = Path(__file__).resolve().parents[1]
BANK = {}
C = 1
REFS = {
1: [('Bosch: Vehicle integration platform','https://www.bosch-mobility.com/en/solutions/vehicle-computer/vehicle-integration-platform/'),('Bosch: Control units','https://www.bosch-mobility.com/en/solutions/control-units/')],
2: [('Arm: CPU architecture','https://www.arm.com/architecture/cpu'),('Linux: Dynamic DMA mapping guide','https://www.kernel.org/doc/html/latest/core-api/dma-api-howto.html')],
3: [('TI: Open drain pull-up selection','https://www.ti.com/lit/an/slva485/slva485.pdf'),('TI Hercules: Board design','https://software-dl.ti.com/hercules/hercules_docs/latest/hercules/Hardware_Kits/hardware_kits.html')],
4: [('Linux: System sleep states','https://www.kernel.org/doc/html/latest/admin-guide/pm/sleep-states.html'),('TI: Power sequencing','https://www.ti.com/document-viewer/lit/html/SSZTAP3/GUID-543A8FAB-B6AE-4F74-9D8F-B9C3ED30F21C')],
5: [('Linux: Core API','https://www.kernel.org/doc/html/latest/core-api/index.html'),('Linux: Locking','https://www.kernel.org/doc/html/latest/locking/index.html')],
6: [('RFC 791: Internet Protocol','https://www.rfc-editor.org/rfc/rfc791'),('RFC 768: User Datagram Protocol','https://www.rfc-editor.org/rfc/rfc768')],
7: [('Kvaser: CAN protocol tutorial','https://kvaser.com/can-protocol-tutorial/'),('Kvaser: CAN frame types','https://kvaser.com/canlib-webhelp/page_user_guide_can_frame_types_types.htm')],
}

def add(topic, question, answer, explanation, kind='short', difficulty=2, options=None, wrongs=None, context='', **extra):
    rows = BANK.setdefault(C, [])
    n = len(rows)+1
    chapter = f'ch{C:02}'
    op = options or []
    reasons = wrongs or {}
    q = dict(id=f'{chapter}-{n:03}',chapterId=chapter,subchapterId=f'{chapter}-s{min(3,(n-1)//9+1)}',knowledgePointIds=[topic],type=kind,difficulty=difficulty,title=topic,question=question,options=op,correctAnswers=answer if isinstance(answer,list) else [str(answer)],explanation=explanation,optionExplanations=reasons,engineeringContext=context or f'ADCU 工程训练：{topic}。题设数值和接口边界为教学条件，具体项目需核对接口规范。',commonMistakes=[extra.pop('mistake', '忽略题设适用条件：'+explanation.split('；')[-1])],terminology=[dict(term=topic,fullName=extra.pop('fullName',topic),definition=explanation.split('；')[0])],references=[dict(title=t,url=u) for t,u in REFS[C]],relatedQuestionIds=[],tags=[topic,kind,'ADCU'],estimatedTime=45 if op else 120,version='1.0.0',verificationStatus='verified')
    if not op and kind not in ('fill','calculation'):
        q['scoringRubric'] = [x.strip('。 ') for x in str(answer).split('；') if x.strip('。 ')]
    q.update(extra)
    rows.append(q)

def mc(topic,question,correct,exp,*distractors,difficulty=2,context='',**extra):
    """Distractors are explicit text/reason pairs. Rotate the correct location."""
    assert len(distractors)==3
    entries=[(correct,exp),*distractors]
    shift=len(BANK.get(C,[]))%4
    entries=entries[-shift:]+entries[:-shift] if shift else entries
    options=[dict(id=chr(65+i),text=x[0]) for i,x in enumerate(entries)]
    correct_id=next(o['id'] for o in options if o['text']==correct)
    extra.setdefault('mistake',f'误选“{distractors[0][0]}”：{distractors[0][1]}')
    add(topic,question,[correct_id],exp,'single',difficulty,options,{chr(65+i):x[1] for i,x in enumerate(entries)},context,**extra)

def calc(topic,question,value,formula,exp,unit='',**extra):
    add(topic,question+'（仅输入数值'+('，单位 '+unit if unit else '')+'）',str(value),exp,'calculation',3,numericAnswer=value,tolerance=1e-6,calculationFormula=formula,**extra)

# Chapter 01: architecture, interfaces and allocation
C=1
mc('OEM','整车项目语境中，OEM 通常指哪一角色？','整车制造商','OEM 为整车产品及其整车级集成负责；供应链角色不等于某一种芯片或软件层。',('直接向整车厂供货的一级供应商','这通常称 Tier 1，职责由合同定义。'),('只进行芯片封装的工厂','封装是半导体产业环节，不能定义 OEM。'),('车内以太网交换机','交换机是网络设备，不是产业角色。'),fullName='Original Equipment Manufacturer',difficulty=1)
mc('ECU','ECU 的英文全称是哪一个？','Electronic Control Unit','ECU 是电子控制单元；它可以组合采集、计算、通信和控制能力。',('Ethernet Cable Unit','ECU 不是线束名称。'),('Engine Clock Utility','ECU 不仅限于发动机或时钟。'),('Electrical Current Unit','电流的单位是安培，不是 ECU。'),fullName='Electronic Control Unit',difficulty=1)
mc('Zonal Architecture','区域架构中，划分 ZCU 的主要依据是什么？','物理位置及附近的 I/O 连接','Zone 按空间汇聚附近连接；功能逻辑可集中到车辆计算机，空间分区与功能域分区可以共存。',('每一种算法各放一个 ECU','这是按功能拆分，未体现空间汇聚。'),('只按诊断服务 SID 分组','诊断服务不是布置区域的主要依据。'),('按 CPU 主频分组','主频是资源参数，不是车辆空间关系。'))
mc('Domain Architecture','将车身、底盘、智驾功能分别集中到各域控制器，最贴切的描述是什么？','Domain-oriented E/E architecture','域架构按功能域组织计算与控制；域内仍可存在分布式传感器和执行器。',('所有 ECU 完全独立且没有域汇聚','与题设的功能汇聚不符。'),('必然是全车唯一 SoC','域集中不要求全车唯一计算芯片。'),('只改变车载 IP 地址','地址规划不能定义功能分区。'))
mc('Sensor / Actuator','在闭环转向控制中，哪一项属于 actuator？','按控制命令施加转向力矩的电机','执行器将控制输出转成物理作用；传感器负责测量而非执行控制。',('测量横摆角速度的 IMU','IMU 提供测量值，是传感器。'),('提供车道线图像的摄像头','摄像头属于感知输入。'),('存储控制标定的 Flash','Flash 是存储设备。'))
mc('ADCU Boundary','审查 ADCU 的系统边界时，哪项信息最直接？','外部接口、输入输出及分配到 ADCU 的职责','边界要说明哪些功能由本系统承担、依赖什么外部实体、通过什么接口交互；不能仅靠名称推断。',('只看 SoC 的 TOPS','算力不包含外部职责及接口约束。'),('只看壳体颜色','外观不能表达功能分配。'),('默认 ADCU 同时控制所有制动执行器','执行器归属需要系统分配，不能假设。'),difficulty=3)
mc('Hybrid Architecture','一辆车同时保留发动机 ECU、智驾域控制器和区域 I/O 节点，如何理解？','混合架构可以同时采用分布式、域和区域元素','架构演进常受复用、成本和安全边界约束；多种拓扑元素共存是可描述的工程状态。',('只要有区域节点便不允许有独立 ECU','区域汇聚并不禁止已有独立控制器。'),('必然无法运行','架构是否可运行取决于设计和验证。'),('所有节点必须使用相同处理器','计算平台一致不是混合架构的必要条件。'))
mc('Gateway','CAN 与 Ethernet 两侧的应用需要语义转换，最应明确什么？','信号到服务的映射、时效和错误语义','网关跨协议转发不仅是搬运字节；数据有效性、超时和缩放都属于端到端接口契约。',('只验证两端插头能插入','物理连接不足以保证语义互通。'),('原样复制整个 CAN 电气波形到 IP','波形与应用载荷属于不同层次。'),('忽略不同网络的时间戳','忽略时间可能使过期数据被误用。'),difficulty=3)
mc('SDV','Software-defined Vehicle 对底层工程最合理的含义是什么？','软件能力与硬件平台解耦并支持受控演进','SDV 强调软件对功能与生命周期的影响；它仍依赖硬件能力、资源预算和安全边界。',('车辆不再需要硬件验证','软件化不能消除电气与硬件风险。'),('任何 ECU 均可无约束远程更新','更新仍受兼容性、签名和电源条件约束。'),('所有控制必须迁移到云端','车端时效和可用性需求不能由该名称取消。'),fullName='Software-defined Vehicle')
mc('SOA','服务接口相比直接暴露内部寄存器，主要改善什么？','通过稳定契约隐藏实现细节','SOA 以可发现或可调用的服务组织功能；接口兼容仍需管理版本、错误与时序。',('自动使任何调用零延迟','抽象并不消除传输和调度延迟。'),('保证所有服务总在线','可用性须单独检测。'),('不再需要数据类型定义','服务契约更需要明确数据类型。'),fullName='Service-oriented Architecture')
add('ADCU Interfaces','【多选】哪些应进入 ADCU 外部接口清单？',['A','C'],'电源和唤醒影响状态；感知数据及其时效影响功能输入。内部局部变量和私人习惯不构成外部接口。','multiple',2,[{'id':'A','text':'供电、地及唤醒输入'},{'id':'B','text':'某函数内部未导出的局部变量'},{'id':'C','text':'摄像头数据格式和时间戳契约'},{'id':'D','text':'开发者编辑器主题'}],{'A':'电气边界属于系统接口。','B':'没有跨边界交互的局部变量不是外部接口。','C':'感知载荷和时效都是输入契约。','D':'个人工具偏好不是产品接口。'})
add('Architecture Allocation','【判断】采用集中式计算后，传感器、执行器及其供电和诊断责任自然消失。',['B'],'计算集中只改变功能分配；外设及接口责任仍必须明确并验证。','boolean',1,[{'id':'A','text':'正确'},{'id':'B','text':'错误'}],{'A':'将计算位置变化误当成物理功能消失。','B':'测量、执行和故障处理仍然需要系统设计。'})
add('BMS','电池包 ECU 负责单体电压采集、SOC 估算及充放电保护。在系统功能分配表中，这类控制器通常缩写为哪三个英文字母？',['bms'],'这些职责属于 Battery Management System，即 BMS（电池管理系统）；BCM 是 Body Control Module，通常用于车身控制，不能仅因二者都是控制器就混用缩写。','fill',1,fullName='Battery Management System',context='核对 ADCU 与电池管理系统交换的供电可用性和车辆状态接口时，先辨明 BMS 与 BCM 的职责，再查询项目通信矩阵。',mistake='把电池管理 BMS 与车身控制 BCM 混淆，导致接口责任方分配错误。',version='1.0.1')
calc('Camera Bandwidth','教学模型：单路原始图像 1280×720，12 bit/pixel，30 fps，不计任何协议开销。吞吐量是多少 Mbit/s？',331.776,'R = width × height × bits_per_pixel × fps / 10^6','1280×720×12×30 = 331776000 bit/s，除以 10^6 得 331.776 Mbit/s；实际链路还需计入封装和消隐开销。','Mbit/s')
calc('Latency Budget','教学链路的感知、融合、规划、网络延迟依次为 20、8、12、5 ms，假设严格串行且无重叠。总延迟是多少 ms？',45,'T = T_perception + T_fusion + T_planning + T_network','20+8+12+5=45 ms；串行模型才能直接求和，流水线稳态吞吐不能用同一数值直接替代。','ms')
calc('I/O Aggregation','教学线束模型：8 个传感器分别布线平均 3 m；区域汇聚后每路 0.5 m，另加 4 m 上行线。节省长度是多少 m？',16,'L_saved = 8×3 − (8×0.5 + 4)','原长度 24 m，新长度 8 m，节省 16 m；此为线长模型，未计算冗余和电源分配。','m')
add('Tier 1 / Tier 2','一家企业向 ADCU 总成供应商供货 PMIC，而该总成供应商直接向车厂交付 ADCU。如何描述两者角色及责任边界？','按该供应关系，PMIC 企业是 Tier 2，总成企业是 Tier 1；用合同明确芯片失效分析、总成验证与整车集成责任','Tier 表示具体供应链关系而不是企业永久等级；同一公司可能在另一项目直接向 OEM 供货。',difficulty=2)
add('FSI Boundary','项目经理说“FSI 一定负责全车上下电”。为何不能直接写入通用 ADCU 架构？','FSI 的功能取决于芯片平台和项目分工；应读取该 SoC TRM、安全手册及系统接口分配；区分芯片内监控与整车电源控制','名称不构成统一职责约定。外部 MCU、PMIC、网关和 FSI 的责任必须逐条分配，避免将某项目实现当成行业规定。','requirement',4)
add('Centralized Compute Failure','两个原本独立的功能合并到同一 SoC 后，应新增哪些集成分析？','分析共享电源、内存、调度和通信的共同失效；检查资源隔离、启动顺序和故障降级；验证同时高负载条件','整合提高资源共享，也引入相关性；正常单功能测试无法证明共享资源失效时仍满足要求。','scenario',4)
add('Sensor Time Alignment','相机显示前车已减速，Radar 距离仍持续减小但时间戳早了 100 ms。提出优先检查项。','核对采样时钟和时间同步；检查时间戳语义、缓存与链路延迟；按统一时间轴对齐后再分析融合算法','不同时间的数据不可直接比较。先排除时间基准和缓存问题，再评估传感器精度与融合逻辑。','troubleshooting',4)
add('Architecture Diagram','用文字描述 Sensor→ADCU→Actuator 的闭环，并说明反馈为什么重要。','传感器采集车辆或环境状态；ADCU 基于目标与状态计算控制命令；执行器改变物理状态，传感器反馈用于检测偏差','闭环将实际输出与期望比较；单看命令发送成功不能证明车辆已达到目标。',diagram='flowchart LR\nS[Sensor] --> C[ADCU]\nC --> A[Actuator]\nA --> P[Physical system]\nP --> S')
add('Interface Ownership','制动控制器认为请求单位是百分比，ADCU 发送的却是 0–1 浮点值。根因与纠正证据是什么？','接口单位和取值范围未达成一致；修订 ICD 并指定缩放、范围、无效值与版本；用边界值和抓包证明两侧一致','通信成功不代表语义正确。应追踪系统分配和接口评审，而非只对发送函数打补丁。','troubleshooting',3)
add('Architecture Trade-off','客户要求所有信号通过一个中央网关。请列出至少三个评审维度。','吞吐和最坏时延；网关故障对多个功能的影响；启动可用性、诊断、网络安全与冗余成本','集中转发可能简化拓扑，但是否合理必须结合端到端预算和失效影响；没有适用所有车型的唯一答案。','scenario',5)
add('Sensor Diversity','为何不能仅凭“有 Camera、Radar、LiDAR 三类传感器”就宣布感知系统无共同失效？','检查共同供电、时间同步、清洁与通信依赖；评估相同环境对不同传感器的影响；用独立性分析和故障注入提供证据','模态多样性可以减少部分相关性，却不能消除共享基础设施或共同环境造成的失效。','short',4)
add('Deployment Allocation','一个服务从外部 MCU 迁移到 AP，接口名字保持不变。还应更新哪些工程资产？','更新部署和资源分配；更新启动、故障、时序及电源依赖；重做接口兼容与安全相关影响验证','API 名字稳定只覆盖表面契约；运行时平台改变会影响实时性、可用性和失效模式。','scenario',4)

# Chapter 02: computing and memory
C=2
mc('SoC','System on Chip 最准确的描述是什么？','在单芯片上集成处理器及多种系统功能','SoC 描述系统功能集成；具体是否集成 GPU、NPU、PHY 或存储控制器需看型号。',('装在同一 PCB 上的所有器件','PCB 集成不是单芯片集成。'),('任何单独电阻','电阻不构成系统计算芯片。'),('只可能含一个 CPU core','SoC 可集成多个处理器核和加速器。'),fullName='System on Chip',difficulty=1)
mc('Die / Package','Die 与 Package 的关系是什么？','Die 是硅裸片，Package 提供封装与外部连接','一个封装可包含一个或多个裸片；不要把封装数量直接当作处理器核数量。',('两者都表示整块 PCB','PCB 是电路板，与裸片和封装不同。'),('Package 必定只有一个 core','核数由裸片设计决定。'),('Die 就是编译后的 ELF 文件','ELF 是软件文件格式。'),difficulty=1)
mc('Cortex Profiles','哪一组与 Arm 处理器家族的典型定位相符？','Cortex-A：应用；Cortex-R：实时；Cortex-M：微控制器','A、R、M 对应不同架构配置与使用重点；具体功能仍需查对应核手册。',('所有 Cortex-R 都没有任何实时需求','与 R profile 的定位相反。'),('Cortex-M 是显卡家族','M 不是 GPU 系列。'),('Cortex-A 只能执行裸机单线程','A 可以运行复杂操作系统，不限于此。'),difficulty=1)
mc('DMA','DMA 主要减少哪一类 CPU 工作？','在内存和外设之间逐字节搬运数据','DMA 执行配置后的数据传输；CPU 仍需负责映射、同步、完成事件和错误处理。',('自动替代所有算法计算','数据搬运不等于算法实现。'),('自动保证所有缓存一致','一致性取决于硬件和 DMA API 使用。'),('不再需要任何内存地址','DMA 必须使用设备可访问的地址。'),fullName='Direct Memory Access')
mc('MMU / IOMMU','IOMMU 与 CPU MMU 的关键对象差异是什么？','IOMMU 面向设备 DMA 地址转换与隔离','CPU MMU 服务处理器地址空间；IOMMU 对设备发起的访问提供映射或保护，具体能力由平台决定。',('IOMMU 是显示器亮度控制器','其对象是设备内存访问。'),('CPU MMU 只处理以太网帧','MMU 处理 CPU 地址转换。'),('两者都只是温度传感器','与内存管理无关。'))
mc('TCM','为何将关键实时数据放入 TCM 可能有利？','访问路径更可预测，但仍需核对该平台时序','TCM 为紧耦合存储，常用于对可预测性有要求的代码或数据；并非所有平台都提供相同结构。',('容量永远比 DDR 大','TCM 常较小，容量取决于实现。'),('掉电后必定保留数据','TCM 通常是易失性存储。'),('存入 TCM 后无须考虑任何总线竞争','系统仍存在其他资源与执行路径。'),fullName='Tightly Coupled Memory')
mc('ECC','ECC 的主要作用是什么？','根据编码冗余检测并在能力范围内纠正存储错误','ECC 的检测纠错能力由码型决定；不能把常见 SECDED 直接等同于纠正任意多位错误。',('加密所有内存数据','纠错码不等同于密码学加密。'),('保证软件不会越界','合法编码的数据也可能被软件写错。'),('自动修复所有永久短路','硬件故障可能超出纠错能力。'),fullName='Error Correcting Code')
mc('Lockstep','双核 lockstep 的典型目的是什么？','比较冗余执行结果以发现计算差异','锁步通过冗余与比较支持故障检测；不是把两个核的算力简单相加。',('获得独立双线程两倍吞吐','冗余执行通常处理相同工作。'),('自动证明整个 ECU 达到 ASIL D','系统安全还依赖架构、诊断覆盖和流程。'),('取代所有内存保护','锁步不覆盖全部存储故障。'))
mc('Mailbox IPC','异构核共享内存后再发 mailbox 通知，为什么仍要考虑内存屏障？','让数据可见性与通知顺序满足接收端预期','写共享数据、缓存维护与发通知必须按平台协议协调；通知到达不能证明缓存已同步。',('Mailbox 自动复制全部 DDR','mailbox 常传事件或小数据，不替代共享内存。'),('volatile 总能完成跨核缓存同步','volatile 不提供完整硬件一致性语义。'),('通知次数越多就不会有竞争','事件频率不能解决顺序和所有权。'),difficulty=3)
mc('TOPS / Latency','同样标称 TOPS 的两块 NPU，模型端到端时延能否保证相同？','不能，还受精度、算子支持、内存和调度影响','TOPS 是特定条件下的运算吞吐指标；端到端性能必须以实际模型和数据链路测量。',('可以，TOPS 是帧率的唯一决定因素','访存和未加速算子可能主导时延。'),('可以，只需同一外壳','外壳不决定计算图执行。'),('所有模型时延都等于 1/TOPS','运算量、单位和实现差异均被忽略。'),difficulty=3)
add('Heterogeneous Computing','【多选】异构 SoC 的资源分配需要考虑哪些信息？',['B','D'],'任务特性与设备访存/同步约束共同决定部署；器件名字和封装颜色无法替代执行分析。','multiple',3,[{'id':'A','text':'只看封装颜色'},{'id':'B','text':'任务并行度、实时期限及支持算子'},{'id':'C','text':'假定所有核使用完全相同缓存策略'},{'id':'D','text':'数据传输成本及共享缓冲区所有权'}],{'A':'颜色不是执行资源指标。','B':'计算特征和时限决定适配性。','C':'异构设备可能不缓存一致。','D':'搬运和同步可能抵消加速收益。'})
add('Watchdog','【判断】只要任意线程持续喂狗，就能证明所有关键任务都健康。',['B'],'盲目喂狗只表明喂狗路径存活；应结合关键任务检查点、时序窗口和监督策略。','boolean',2,[{'id':'A','text':'正确'},{'id':'B','text':'错误'}],{'A':'后台喂狗线程可能掩盖关键任务死锁。','B':'系统健康需要对关键功能完成情况作监督。'})
add('SRAM','片内某存储块在供电保持时无需像 DRAM 那样周期刷新，但断电会丢失内容。若候选为 SRAM、NOR Flash、EEPROM，请填写符合这些特征的器件类型。',['sram'],'候选中 SRAM（Static Random Access Memory）符合条件；其存储单元在供电保持时不依赖 DRAM 式周期刷新，但仍是易失性存储。NOR Flash 与 EEPROM 是非易失性存储，不能据无需刷新这一项就把它们与 SRAM 混同。','fill',2,fullName='Static Random Access Memory',context='分析 AP 或 Safety Island 的上下电保留需求时，需要区分片内 SRAM 的数据保留电源与非易失性存储，避免误以为 warm reset 或断电后所有缓冲区都可复用。',mistake='把“无需 DRAM 式刷新”误认为“掉电不丢失”，忽视易失性和刷新方式是两个维度。',version='1.0.1')
calc('Memory Footprint','教学模型：四路各 1920×1080 的图像，每像素 2 byte，每路保留 3 帧。不计对齐和元数据，总缓冲区是多少 byte？',49766400,'M = 4 × 1920 × 1080 × 2 × 3','单帧 4147200 byte，12 个帧缓冲共 49766400 byte；实际分配还需计入 stride 和对齐。','byte')
calc('DMA Transfer Time','理想 DMA 持续带宽 800 MB/s（十进制），搬运 4 MB，忽略启动成本。耗时多少 ms？',5,'t_ms = 4 / 800 × 1000','4 MB ÷ 800 MB/s=0.005 s=5 ms；共享总线竞争会增大实际耗时。','ms')
calc('CPU Utilization','教学周期调度：任务 A 每 10 ms 执行 2 ms，B 每 20 ms 执行 3 ms，单核且不计开销。利用率是多少百分比？',35,'U = (2/10 + 3/20) × 100%','利用率为 20%+15%=35%；利用率低于 100% 是必要资源检查，不能单独证明所有截止期可满足。','%')
add('Cache Coherency','CPU 修改发送缓冲区后 DMA 发出了旧数据。给出三项优先核查。','核查 coherent/streaming DMA API 及方向；核查同步操作、cache line 对齐和所有权转移；确认设备读取的是正确 DMA 地址','DMA 设备地址不一定等于 CPU 虚拟地址。先确定映射类型，再根据平台 API 同步，避免仅添加任意延时。','troubleshooting',4)
add('External MCU / Safety Island','比较外部 MCU 与集成 Safety Island 时，为何不能只比 CPU 主频？','比较电源、时钟、复位及故障独立性；比较接口延迟、监督能力和安全手册假设；结合系统安全分配与成本','集成可能降低通信开销，但共享基础设施也影响独立性；外置并不自动满足全部安全目标。','scenario',5)
add('NOR / NAND','启动代码选择 NOR，日志存储选择 NAND，设计评审应分别核查什么？','核查启动访问方式与 ROM 支持；核查 NAND ECC、坏块、擦写寿命及掉电行为；按实际器件规格验证','选择依据是访问和可靠性需求，而非笼统地说一种 Flash 永远更好；管理型存储也有自身控制器行为。','short',3)
add('DVFS Timing','开启 DVFS 后仅在低频时 CAN 接收任务超时，如何验证根因？','记录 CPU/总线频率和任务执行时间；比较最坏负载下的调度与中断延迟；在固定频率对照并检查超时计算时基','降频同时影响执行预算与部分时钟域。相关性需要时间对齐和对照试验，不应直接扩大全部超时。','troubleshooting',4)
add('IPC Ownership','共享环形队列的 producer 在 consumer 读完前覆写同一槽位。请说明缺失的协议。','缺失槽位所有权与可用性握手；用 head/tail 或序列号判断空间和数据；以 acquire/release 或平台等效同步保证发布顺序','共享内存不是自动消息队列。必须同时满足边界、顺序和生命周期约束。','code',4,codeBlock='/* Teaching pseudocode: no ownership check */\nshared.slot = next_frame;\nmailbox_notify();',language='c')
add('Reset Domains','AP warm reset 后 FSI 仍运行，双方通信状态可能出什么问题？','FSI 可能持有旧会话或队列状态；AP 应重新握手并协商协议代次；检查共享内存初始化和复位域表','不同复位域的生存期不一致。使用 epoch/session 等机制识别旧消息，具体复位行为需看 TRM。','scenario',4)
add('Latency / Throughput','流水线每 10 ms 输出一帧，但单帧从进入到输出需 40 ms。分别写出帧率与单帧延迟。','稳态吞吐为 100 fps；端到端单帧延迟为 40 ms；二者衡量不同性能维度','流水线可让多个帧重叠处理；输出间隔不能直接用作单帧经历的总时间。','short',2)
add('Memory Protection','外设 DMA 越界改写 AP 的控制表。为何只给 AP 线程加 mutex 无法解决？','mutex 只约束遵守该锁的软件线程；应限制设备 DMA 地址范围并核查描述符；使用平台支持的 IOMMU/防火墙和错误上报','设备不参与普通线程锁。应从地址授权和描述符生命周期隔离非法访问。','troubleshooting',4)
add('Boot Storage Dependency','系统在 DDR 初始化前读取放在 DDR 的启动配置而崩溃。如何调整依赖？','在可用的片内存储或已初始化介质放置早期配置；先完成 DDR 训练再访问 DDR；通过启动阶段图验证读写依赖','启动阶段必须只依赖当时可用资源；不能通过延时替代内存控制器初始化和训练成功证据。','scenario',3)

# Chapter 03: electronics, buses and measurement
C=3
mc('Voltage / Current','电压和电流的正确对应关系是什么？','电压是电势差，电流是电荷流动率','电压单位 V，电流单位 A；两者关系取决于元件特性，不能把电压高直接等同于电流大。',('电压单位是安培','安培是电流单位。'),('电流单位是欧姆','欧姆是电阻单位。'),('所有电路中电流只由电压决定','还需知道阻抗和工作状态。'),difficulty=1)
mc('Open-drain','开漏输出要在释放时得到可靠高电平，通常需要什么？','适当的上拉和兼容的逻辑电平','开漏晶体管能下拉，释放后由上拉及负载决定电压；上拉需兼顾上升时间、漏电与灌电流。',('让引脚悬空且不考虑漏电','悬空电平不可保证。'),('直接短接到电源且允许下拉','下拉时会形成大电流，可能损坏器件。'),('同时由另一推挽引脚永久强拉低','将无法得到高电平且可能冲突。'),difficulty=2)
mc('Decoupling','IC 供电脚附近放置去耦电容的主要目的是什么？','提供局部瞬态电流并减小高频供电扰动','电容与低电感回路共同降低瞬态压降；容量和布局都重要，不能只比较标称电容量。',('使任何输入电压永久稳压','电容不能取代稳压器。'),('保证晶体频率永不漂移','时钟精度由振荡器及其环境决定。'),('把直流电源变成永久开路','稳态理想电容不导直流但电源仍通过其他路径供电。'))
mc('LDO / Buck','从 12 V 给 1 A 负载产生 5 V，理想 LDO 的主要问题是什么？','约 7 W 的压差损耗需散热评估','LDO 损耗近似 (Vin−Vout)I；Buck 可降低平均损耗但引入开关纹波和 EMI 设计问题。',('输出功率必然为零','负载仍可得到 5 W，只是输入损耗高。'),('LDO 自动将剩余能量无损回收','线性调节通常将压差转为热。'),('输出电流一定等于 12/5 A','电流由负载与限流特性决定。'),fullName='Low Dropout Regulator')
mc('Active Low','复位信号名 RESET_N 通常提示什么，最终以何为准？','低电平有效，仍以器件手册为准','_N 常用于负逻辑命名；真实有效电平、阈值和脉宽必须查该引脚说明。',('一定是 5 V 高电平有效','名称暗示负逻辑且电压未知。'),('N 表示网络速率','不符合常见信号命名。'),('引脚从不需要电平定义','复位接口必须明确电气及时序条件。'),difficulty=1)
mc('PHY / MAC','以太网 PHY 与 MAC 的典型职责如何区分？','PHY 处理物理介质信号，MAC 处理链路层帧访问','PHY 和 MAC 属于不同子层；链路状态、MDIO 配置和帧计数需要分层检查。',('PHY 专门运行应用的 JSON 解析','这是上层软件工作。'),('MAC 就是电源管理芯片','PMIC 才是电源管理器件缩写。'),('两个词都仅指连接器','连接器不是这两个协议功能层。'))
mc('I2C / SPI','一般 I2C 总线与常见 SPI 接口相比，哪项描述合理？','I2C 常用开漏共享线；SPI 常见独立片选','这是常用接口组织，具体速率、模式和电平需看器件；不能仅凭接口名假设所有参数。',('I2C 无需任何时钟','I2C 的 SCL 是时钟线。'),('SPI 固定只有一个设备且不能扩展','片选或链式配置可支持多设备。'),('两种接口都只能传模拟电压幅值','两者传输数字信息。'))
mc('Oscilloscope / DMM','怀疑 20 μs 的供电跌落触发复位，优先用什么取证？','合适探测与触发配置的示波器','瞬态事件应观察时域波形并与 reset 对齐；DMM 平均读数可能看不到短脉冲。',('只读万用表稳定的平均电压','短事件可能被积分平均。'),('仅检查软件版本字符串','不能测量电源瞬态。'),('仅增加日志输出频率','日志不等同于高带宽电气测量。'),difficulty=3)
mc('TVS / Fuse','TVS 与保险丝的常见分工是什么？','TVS 钳位瞬态过压，保险丝限制持续过流能量','两者需要配合电源阻抗、浪涌能力和保护协调设计；不能相互无条件替代。',('TVS 是无限功率的稳压电源','其脉冲能量承受能力有限。'),('保险丝能消除所有纳秒尖峰','保险丝动作机制不足以替代瞬态钳位。'),('两者只用于测量温度','不是温度测量器件。'),fullName='Transient Voltage Suppressor')
mc('Pinmux','GPIO 引脚电平一直不变，软件寄存器写入正常。最值得先核查什么？','该引脚是否仍复用为其他外设功能','同一焊球可能由不同控制器驱动；先确认 pinmux、方向、供电域和测点，再分析业务逻辑。',('立即重写整个操作系统','没有证据支持大范围修改。'),('假定写寄存器必然改变外部焊球','复用、输出使能和电源域可能阻断作用。'),('只改变编辑器编码','与引脚功能无关。'),difficulty=3)
add('Schematic Review','【多选】审查外部 3.3 V 信号接入 SoC 时应查哪些？',['A','D'],'输入容限和掉电注入决定是否安全；电平转换还要核对方向、时序和上电关系。','multiple',3,[{'id':'A','text':'SoC 引脚最大额定值及输入阈值'},{'id':'B','text':'只看网络名是否相同'},{'id':'C','text':'默认全部 GPIO 均耐受 5 V'},{'id':'D','text':'SoC 断电时是否存在反向灌电'}],{'A':'数值决定兼容性和损坏边界。','B':'同名网络不能证明电压兼容。','C':'容限取决于具体引脚和模式。','D':'保护二极管或转换器可能形成非预期供电。'})
add('Ground Offset','【判断】两个 ECU 都标有 GND，因此它们地电位在任何电流条件下都严格相同。',['B'],'线束和连接器具有阻抗；回流电流会造成地电位差，应按接口容限分析和测量。','boolean',2,[{'id':'A','text':'正确'},{'id':'B','text':'错误'}],{'A':'忽略实际导线电阻、电感和接触阻抗。','B':'地标识是参考网络，不代表任意位置零阻抗。'})
add('PWM','PWM 的英文全称是什么？',['pulse width modulation'],'PWM 是 Pulse Width Modulation，脉宽调制；占空比与频率是不同参数。','fill',1,fullName='Pulse Width Modulation')
calc('Ohm Law','教学纯电阻负载 R=120 Ω，两端 V=12 V，电流多少 A？',0.1,'I=V/R=12/120','按欧姆定律 I=12 V/120 Ω=0.1 A；该模型假定电阻线性且温升影响忽略。','A')
calc('Resistor Dissipation','教学电路：10 Ω 电阻连续流过 0.4 A，耗散功率多少 W？',1.6,'P=I²R=0.4²×10','P=0.16×10=1.6 W；选择额定功率还需环境温度、降额与瞬态裕量。','W')
calc('RC Time Constant','10 kΩ 上拉与 100 pF 线路电容组成理想一阶 RC，时间常数多少 μs？',1,'τ=RC=10000×100×10^-12 s','τ=10^-6 s=1 μs；达到数字高阈值所需时间与阈值比例有关，不等于固定一个 τ。','μs')
add('Buck Ripple','ADC 采样中出现与 Buck 开关频率相关的干扰，提出逐步验证方法。','用短接地探头测电源及 ADC 参考纹波；同步触发比较采样时刻与开关边沿；检查回流、去耦、布线和滤波后做对照','相关频率可定位耦合路径，但不能只凭频谱断言具体元件失效；需要测点和布线证据。','troubleshooting',4)
add('Push-pull Contention','两个推挽 GPIO 直接相连，一个输出高、另一个输出低。说明风险和安全修正。','输出级之间形成争用电流；检查器件容限并停止冲突驱动；按接口需求改为单向、三态仲裁或开漏加上拉','推挽高低均主动驱动，不能当作开漏线与连接；软件切换还需避免瞬时重叠。','scenario',3)
add('Reset Sequence','PMIC 输出开始上升就释放 POR，偶尔启动失败。应测量哪些时序？','同时测量各供电轨、时钟、PGOOD 和 reset；对照最小稳定时间及电源顺序；覆盖温度与电压边界','电压开始上升不代表电源已进入允许范围。复位释放需要满足具体 SoC 的电气及时钟条件。','troubleshooting',4)
add('ADC Scaling','12 bit ADC 教学模型取值 0–4095 对应 0–3.3 V，分压系数为 1/4。raw=2048 时如何还原输入？','先计算 ADC 引脚电压 2048/4095×3.3 V；再除以 1/4 得约 6.402 V；考虑参考误差、量化与电阻容差','题设使用端点映射模型。真实 ADC 的转移函数和标定需看 datasheet，不能默认所有 ADC 都采用该公式。','short',3,calculationFormula='Vin = raw/4095×3.3×4')
add('Logic Analyzer','I2C 逻辑分析仪解码没有 ACK，但示波器显示 SDA 上升很慢。为什么数字解码不足以判断根因？','数字解码只按阈值解释波形；需测上升时间、低电平、上拉与总线电容；排除电气不合规后再查地址和协议','解码失败可能来自电气边沿而非设备地址。把模拟波形与协议事件对齐可缩小故障层。','troubleshooting',4)
add('High-Z','解释 High-Z 与逻辑 0 的区别，并说明输入默认态怎么保证。','High-Z 是高阻态、不主动驱动；逻辑 0 是受控低电平；输入默认态需用适当上下拉及漏电预算保证','高阻节点可被外部电路决定电平或悬浮；不能将“未驱动”当作“确定为低”。','short',2)
add('Crystal / PLL','外部晶振正常，但 CPU 时钟异常，后续应如何分层检查？','检查 PLL 配置、锁定状态和输入选择；检查分频与时钟门控；确认复位、电源和平台规定的锁定等待流程','晶振是参考源，CPU 时钟可能由 PLL、分频器和 mux 派生；参考正常不能证明整个时钟树正常。','troubleshooting',4)
add('Schematic / Layout','原理图去耦连接正确，布局中电容离 IC 很远且回路绕行。为何仍有风险？','长路径增加寄生电感与回流面积；瞬态电流无法有效局部闭合；用布局回路和电源完整性测量验证','原理图描述连接关系，Layout 决定实际几何与寄生参数；连接正确是必要条件而非充分条件。','short',3)
add('MOSFET Gate','用 MCU 直接驱动功率 MOSFET 时，为什么不能只检查阈值电压 Vth？','Vth 仅描述特定小电流导通条件；核查目标电流下 Rds(on) 对 Vgs 的要求；核查栅电荷、开关损耗及驱动电流','达到阈值不等于已充分增强。器件选型应看实际工况曲线及热设计，避免把逻辑高当作充分导通证据。','scenario',4)

# Chapter 04: power states and coordination
C=4
mc('KL30 / KL15','在常见车辆端子命名中，KL30 与 KL15 通常表示什么？','蓄电池常电与点火相关供电/状态','这是常见端子语义；虚拟 KL15、具体引脚和有效条件需查整车项目定义。',('两条固定速率的 CAN 信号','端子名本身不规定网络速率。'),('主 CPU 和 GPU 的名字','不是计算核分类。'),('规定所有车型均为同一电压阈值','端子名称不定义统一阈值。'),difficulty=1)
mc('Hysteresis','使用不同进入和退出阈值，主要解决什么问题？','减少阈值附近噪声造成的反复切换','滞回利用状态记忆形成阈值区间；不能单独滤除所有短脉冲。',('使输入测量永远无误差','滞回不改变传感器精度。'),('将全部状态切换延迟固定为 1 s','时间延迟属于计时/去抖设计。'),('让上下阈值必须相等','阈值分离正是滞回核心。'))
mc('Debounce','欠压需连续保持 20 ms 才触发，这一教学规则主要属于什么？','基于持续时间的去抖','去抖对短暂变化进行时间确认；采样周期、边界及计时复位方式必须定义。',('电流限幅','限流作用于电流，不是条件持续计时。'),('地址转换','与 MMU 无关。'),('加密握手','不属于网络安全协议。'))
mc('Suspend to RAM','典型 Suspend-to-RAM 为什么不能等同于完全断电？','恢复所需 RAM 内容需要保留','STR 保留内存状态以缩短恢复路径；具体电源域和唤醒能力依平台实现。',('RAM 变成永久非易失存储','保留依赖相应供电/刷新。'),('全部外设始终满速运行','低功耗状态通常会关闭部分资源。'),('不需要任何唤醒源','从挂起恢复仍需支持的唤醒路径。'),fullName='Suspend to RAM')
mc('Wakeup Validation','远程唤醒事件后再验证请求，主要目的是什么？','区分有效工作请求与噪声或非目标活动','物理唤醒只说明检测器触发；是否保持 ECU 活跃需结合通信与项目策略确认。',('保证每个总线边沿都立即启动全部应用','这会放大不必要唤醒。'),('取消电气唤醒检测','验证通常位于检测之后。'),('证明车辆已有驾驶员接管','唤醒信号不含该证据。'))
mc('After-run','点火关闭后 ECU 继续运行完成持久化，是哪类需求？','After-run，受控延时运行','After-run 需定义完成条件和超时上限，并考虑电量及故障退路；不应无期限保持。',('无条件立即切断电源','与继续完成工作的题设相反。'),('CPU 指令重排序','这是执行顺序问题。'),('以太网 MAC 学习','与电源延时保持无关。'))
mc('Graceful Shutdown','收到下电请求后，合理的正常路径是什么？','停止新任务、保存必要状态、释放资源并报告就绪','有序下电在限定时间内完成收尾；异常超时需要单独的强制策略与数据完整性设计。',('先断电再保存内存','断电后通常无法完成保存。'),('只置一个标志，不通知依赖方','依赖关系和收尾无法得到保证。'),('永远等待任意应用确认','可能导致持续耗电和无法休眠。'),difficulty=3)
mc('Power Hold','Power Hold 信号设计最需要明确什么？','保持责任方、释放条件及异常超时行为','保持电源是一种跨实体协议；需要处理 AP 崩溃、复位和关机中再次唤醒等竞态。',('固定认为所有车型都高电平有效','有效电平取决于电路。'),('只定义 GPIO 名字','缺少行为及失效策略。'),('只在正常启动测试一次','不能覆盖关机和故障路径。'),difficulty=3)
mc('AON','Always-on 电源域通常用于什么？','维持部分低功耗监控与唤醒能力','AON 只表示相对于受控主域持续可用；有哪些资源属于该域需查平台电源树。',('保证 SoC 全部模块满速常开','这与低功耗域划分目的不符。'),('断电后无源运行所有算法','仍需能源。'),('等价于 DDR 全速运行','DDR 的电源和保留状态独立定义。'),fullName='Always On')
mc('Brownout','电源短暂下降引起处理器异常，首先应关注什么？','供电波形、复位原因及欠压监控配置','Brownout 是供电不足相关条件；需要时域证据并区分源端跌落、线束压降及局部负载突变。',('立即认定为软件堆溢出','缺少软件内存故障证据。'),('只比较平均电压','短瞬态可能被掩盖。'),('只修改 UI 字体','不影响电源故障。'),difficulty=3)
add('Power State Contract','【多选】一个可验证的 ECU 电源状态转换至少应定义哪些？',['B','C'],'事件/guard 决定转换资格，动作和超时决定完成行为；状态名称不能代替转换契约。','multiple',3,[{'id':'A','text':'只有 Sleep 和 Active 两个名字'},{'id':'B','text':'触发事件及前置条件/guard'},{'id':'C','text':'动作、完成确认和超时策略'},{'id':'D','text':'默认每个 OEM 使用同一状态图'}],{'A':'名称不足以执行或测试。','B':'需要明确何时允许转换。','C':'需要明确转换如何完成及失败退路。','D':'OEM 与平台定义可以不同。'})
add('CAN Wakeup','【判断】CAN 收发器触发唤醒就证明 AP 已恢复且应用服务可用。',['B'],'物理唤醒、处理器恢复、网络恢复和应用就绪是不同阶段，需分别观测和计时。','boolean',2,[{'id':'A','text':'正确'},{'id':'B','text':'错误'}],{'A':'将底层事件与应用服务可用性混为一谈。','B':'必须确认完整恢复链路。'})
add('FSM Guard','电源状态机收到 ShutdownReq 后，只有 pendingWrites==0 才允许从 Active 转到 Off。这个决定转换是否可执行的布尔条件称为____（填写英文术语）。',['guard'],'pendingWrites==0 是 guard（守卫条件）；ShutdownReq 是触发事件，进入 Off 或执行关断属于转换目标与动作。Guard 为假时不能仅因事件到达就执行该条转换。','fill',2,fullName='Guard Condition',context='在 FSI 与 AP 下电协调中，把待写数据为零等保护条件显式建模为 guard，并测试事件已到但条件尚未满足的分支；本题状态名和条件为教学模型。',mistake='把收到 ShutdownReq 直接等同于允许下电，漏掉 guard 检查；或把检查条件误称为执行动作。',version='1.0.1')
calc('Sleep Consumption','教学 ECU 休眠电流 2 mA，连续停车 72 h，不计电池自放电，耗电量多少 mAh？',144,'Q = I × t = 2 × 72','电荷量=2 mA×72 h=144 mAh；电池可用容量还受温度、老化和其他节点负载影响。','mAh')
calc('After-run Energy','教学收尾阶段 ECU 恒定消耗 8 W，持续 15 s，消耗能量多少 J？',120,'E=P×t=8×15','能量=8 W×15 s=120 J；它不是功率 120 W，也不能不经电压换算直接写成 mAh。','J')
calc('Debounce Samples','每 5 ms 采样一次；教学规则为连续 4 个样本欠压才触发。首个欠压样本在 t=5 ms，首次触发在多少 ms？',20,'t_trigger = 5 + (4−1)×5','欠压样本在 5、10、15、20 ms，第 4 个在 20 ms；此为按样本计数模型，不等同于从首次样本后再等待整 20 ms。','ms')
add('FSI / AP Shutdown','教学协议：FSI 发 ShutdownReq，AP 保存数据后发 Ready，FSI 断 AP 电源。怎样处理 AP 永不 Ready？','规定可配置且有依据的等待期限；记录超时证据并进入项目定义的降级/强制断电策略；对持久化采用掉电可恢复设计','正常握手和超时退路必须同时存在。题设不规定行业通用超时数值，数值应由数据完整性与电池预算导出。','scenario',4,diagram='sequenceDiagram\nFSI->>AP: ShutdownReq\nAP->>AP: Persist critical data\nAP-->>FSI: Ready\nFSI->>PMIC: Remove AP power')
add('Shutdown Race','AP 已发 Ready，FSI 尚未断电时收到有效唤醒。状态机如何避免先启动应用再被断电？','定义关机与唤醒优先级和可撤销点；用确认或新会话完成取消关机；在电源切换后重新走启动路径并测试临界窗口','单个 Ready 标志不足以解决跨核竞态。需要双方对当前阶段和最终动作达成一致。','scenario',5)
add('Sleep Inhibition','车辆熄火 30 min 仍耗电，日志显示诊断会话反复延长。提出排查顺序。','记录实际电流并确认未休眠的电源域；追踪诊断保持、网络请求和应用引用计数；关联 tester 报文及释放日志后隔离复现','先定位实际保持源，再检查是否合规；直接删除诊断保持可能破坏刷写与诊断流程。','troubleshooting',4)
add('Hysteresis Sequence','教学过温规则：T≥100°C 进入限频，T≤90°C 退出；初态正常。输入 99、101、97、91、89°C 时状态依次如何？','正常、限频、限频、限频、正常；滞回区内保持上一次状态','101 触发进入；97 和 91 未达退出阈值，因此保持；89 才退出。所有温度均为教学阈值。','short',3)
add('Power Sequencing','为何“同时拉高所有 regulator enable”不一定满足 SoC 上电要求？','各轨上升斜率和负载不同；核查先后顺序、轨间压差及 PGOOD；使用实际波形验证而非只看 enable 时刻','使能时刻不是有效电压到达时刻。序列应遵从芯片规定，不能把某板卡顺序推广到其他平台。','short',3)
add('Wake Storm','ECU 每隔几秒自动醒来又睡去，如何区分本地定时器与网络噪声？','保存唤醒原因寄存器及时间戳；同步记录 CAN/Ethernet 活动和电流；分别屏蔽候选源做受控对照并检查清除条件','电流曲线只显示结果。原因寄存器可能被后续代码清除，要在正确阶段读取并排除过期标志。','troubleshooting',4)
add('Suspend Resume Driver','设备在 suspend 时关闭时钟，IRQ 仍到达并访问寄存器。说明风险与处理方向。','无时钟/断电域访问可能挂死或触发总线错误；协调 IRQ 屏蔽与设备 suspend 顺序；按平台机制配置专用 wake IRQ','运行态中断与系统唤醒中断不同。应使用驱动电源管理契约，避免在资源不可用时执行普通 ISR。','code',4,codeBlock='/* Teaching pseudocode */\nsuspend_device() { clock_disable(); }\nirq_handler() { return read_register(STATUS); }',language='c',references=[dict(title='Linux: System suspend and device interrupts',url='https://www.kernel.org/doc/html/latest/power/suspend-and-interrupts.html')])
add('Current Measurement','测静态电流时串入万用表后 ECU 行为改变，可能有哪些测量影响？','电流档分流电阻和导线带来压降；换档或断线可能引发复位；仪表带宽可能漏掉短唤醒，应选合适量程并核对供电','测量装置属于电路的一部分。必须记录接法、负担电压和采样带宽，避免把测量扰动当作产品行为。','troubleshooting',4)
add('Power Requirement','评审“车辆熄火后 ECU 应尽快休眠”。将其改为可验证形式时需补足什么？','明确熄火事件来源和有效性；规定允许保持条件及完成时限；定义休眠电流、测量窗口和异常退路','“尽快”无客观判定依据。数值需由项目预算确定，不能编造通用强制电流或超时值。','requirement',4)

# Chapter 05: embedded execution, concurrency and boot
C=5
mc('HAL / BSP','HAL 与 BSP 的合理区分是什么？','HAL 抽象硬件操作；BSP 适配具体板级平台','两者在实际 SDK 中可能有重叠；审查时应看接口和依赖，不仅凭目录名字。',('HAL 只表示物理散热片','HAL 是 Hardware Abstraction Layer。'),('BSP 是 CAN 的错误帧','BSP 是 Board Support Package。'),('使用 HAL 后完全不需要寄存器知识','调试底层行为仍常需查寄存器和时序。'),difficulty=1)
mc('Process / Thread','常见操作系统中，同一进程内线程通常共享什么？','进程地址空间与部分进程资源','线程通常各有执行上下文和栈，共享地址空间；共享也带来同步和生命周期问题。',('所有线程始终使用同一个栈顶','每个线程通常有独立栈。'),('任何线程都不能访问全局变量','全局内存通常可在线程间共享。'),('每个线程必然拥有独立物理 CPU','线程可在同一核上分时执行。'))
mc('Hard Real-time','硬实时要求的核心是什么？','必须在规定截止期内完成指定行为','关注最坏情况而非仅平均速度；是否满足需考虑调度、阻塞、中断和平台资源。',('平均运行时间比桌面软件短','平均值不能证明截止期约束。'),('必须使用最高主频 CPU','高主频不保证可预测性。'),('偶尔超时也永远不影响需求','硬实时需求正强调时限约束。'))
mc('ISR','在一般中断上下文中，为何应避免不受控阻塞操作？','可能增加中断延迟或违反上下文约束','ISR 常应快速确认事件并将耗时工作下放；具体允许 API 依操作系统上下文规则。',('ISR 永远运行在云端','ISR 是本地中断处理上下文。'),('任何中断都自动拥有无限时间','长中断会挤占其他工作。'),('阻塞总能提高实时性','等待可能使时延无法界定。'),fullName='Interrupt Service Routine')
mc('Mutex / Semaphore','保护共享对象的互斥锁与计数信号量有何常见差异？','mutex 强调互斥和所有权，计数信号量表示可用数量','具体实现规则需看 OS；二值信号量不能在全部语义上自动等同于 mutex。',('mutex 只能保护磁盘文件','可保护内存中的共享状态。'),('计数信号量永远只有 0 和 1','可表示多个资源数量。'),('二者都能阻止不遵守协议的 DMA 写入','普通软件锁不约束外设总线访问。'))
mc('Priority Inversion','低优先级任务持锁，高优先级任务等待，中优先级任务持续抢占低任务，属于什么？','优先级反转','高任务受间接阻塞；优先级继承/上限等协议可缓解，但仍要分析锁链和执行时间。',('缓存必然损坏','题设是调度和锁问题。'),('CPU 温度传感器故障','没有温度证据。'),('单纯数组索引越界','没有地址越界条件。'))
mc('ELF / BIN','ELF 相比纯裸 BIN 通常额外保留哪些信息？','段、节、符号及装载相关元数据','ELF 是结构化可执行/链接格式；BIN 通常只是按工具规则导出的原始字节，需另约定地址。',('BIN 必然保留所有调试符号','裸二进制通常不包含该结构。'),('ELF 只能存图片','ELF 面向目标文件和程序映像。'),('两者都无需说明装载地址','装载仍需明确映射及入口。'),fullName='Executable and Linkable Format')
mc('.bss / .data','常见 C 启动模型中，未显式非零初始化的静态存储对象常位于哪里？','.bss，启动时按规则清零','非零初始化对象通常对应 .data；具体布局以链接脚本和启动实现为准。',('.text，所有变量都当作指令','代码和可写静态数据用途不同。'),('必然只在 CPU 寄存器且不占空间','静态对象需要规定的存储与生存期。'),('只能在函数栈上','静态存储期不同于自动局部变量。'))
mc('Secure Boot','Secure Boot 的直接验证对象主要是什么？','启动映像的可信性/完整性及其授权链','它约束哪些映像可执行；不自动证明应用逻辑无缺陷或刷写过程永不掉电。',('证明程序绝无逻辑 bug','签名并不证明功能正确。'),('证明所有传感器已校准','与传感器校准不同。'),('保证写 Flash 后一定能启动','还需格式、版本和依赖等验证。'))
mc('Stack / Heap','函数递归无界增长首先应警惕什么？','栈空间耗尽及控制流破坏','每层调用会使用栈帧，具体大小依 ABI 和优化；需要有界调用及栈高水位或静态分析。',('Flash 擦除次数必定达到上限','递归不等于 Flash 擦写。'),('CAN ID 自动变为扩展 ID','与 CAN 格式无关。'),('系统内存必定无限增长而不出错','内存容量有限。'))
add('Concurrency Review','【多选】并发共享数据评审应检查哪些？',['A','C'],'正确性同时依赖同步和生命周期；单纯添加日志或 volatile 不能解决全部竞争。','multiple',3,[{'id':'A','text':'所有读写是否遵循相同同步协议'},{'id':'B','text':'只给变量加 volatile 就结束评审'},{'id':'C','text':'对象释放时是否仍有其他执行路径持有引用'},{'id':'D','text':'默认打印日志必定修复竞争'}],{'A':'协议覆盖全部访问才可能有效。','B':'volatile 不提供原子复合操作或所有权。','C':'引用生存期关系到 use-after-free。','D':'日志可能改变时序并掩盖问题。'})
add('ABI','【判断】两个库的 API 函数名一致，就能证明二进制 ABI 兼容。',['B'],'ABI 还包含调用约定、数据布局、符号及平台约定；接口名字相同不足以保证二进制兼容。','boolean',2,[{'id':'A','text':'正确'},{'id':'B','text':'错误'}],{'A':'忽略参数布局、结构体对齐及工具链约定。','B':'需要核查实际 ABI 契约和构建选项。'})
add('WCET','WCET 的英文全称是什么？',['worst case execution time'],'WCET 是 Worst Case Execution Time，最坏情况执行时间；测得平均值不能替代最坏情况界。','fill',1,fullName='Worst Case Execution Time')
calc('Timer Wrap','无符号 8 bit 计数器按模 256 运算，起始值 250，当前值 14；假设只跨一次回卷，经过多少 tick？',20,'Δ = (14−250) mod 256','14−250=-236；模 256 得 20 tick。需要明确位宽和允许的最大测量间隔。','tick')
calc('Task Deadline Budget','教学任务截止期 10 ms，计算 4 ms，最长阻塞 2 ms，中断干扰 1.5 ms，不计其他项。剩余预算多少 ms？',2.5,'slack=10−4−2−1.5','响应预算已使用 7.5 ms，剩余 2.5 ms；真实调度还需覆盖抢占、释放抖动和平台开销。','ms')
calc('Heap Leak','教学进程每 10 s 泄漏 256 byte，持续 1 h，忽略分配器开销；泄漏多少 byte？',92160,'leak = 3600/10 × 256','共有 360 次泄漏，360×256=92160 byte；真实驻留内存增长还可能含分配器元数据与碎片。','byte')
add('Lost Update','两个线程初始都读到 counter=5，各自执行 counter++ 后写回。可能的最终值及原因？','可能为 6；读改写不是一个不可分割操作；用适当的原子加或互斥协议避免更新丢失','两个线程都计算 6 并写回时只保留一次加法。实际 C/C++ 无同步数据竞争还可能导致未定义行为，不能只依赖该简化交错模型。','code',3,codeBlock='// Teaching interleaving model; real C/C++ data race is undefined\nint old = counter;\ncounter = old + 1;',language='c')
add('Deadlock Order','线程 A 持 L1 等 L2，线程 B 持 L2 等 L1。说明原因和一种结构性修复。','存在循环等待；规定一致的全局锁获取顺序；审查异常退出与嵌套调用也遵循顺序','增加重试次数不能根除循环等待。应重构锁顺序或缩小临界区，并验证所有路径释放资源。','code',3,codeBlock='A: lock(L1); lock(L2);\nB: lock(L2); lock(L1);',language='text')
add('Boot Chain','BootROM、一级 Bootloader、二级 Bootloader 和 OS 之间，应如何描述信任链？','每阶段验证下一阶段被授权且完整；受信根及密钥策略来自平台安全设计；验证失败进入受控恢复而非直接跳过','阶段命名因平台而异。可信链要求每次交接满足验证策略，不能仅因为前一阶段可信就信任后续任意字节。','short',3)
add('A/B Update','新槽位可启动一次后立即覆盖旧槽位，有什么风险？','一次启动未证明关键服务健康；需定义启动成功确认与重试计数；在确认前保留可回退槽并协调 anti-rollback 策略','A/B 不是只复制文件。元数据原子性、健康检查和版本策略共同决定失败时能否恢复。','scenario',4)
add('Source Code Reading','面对陌生驱动的 start() 调用，应按什么顺序建立理解？','找到入口和调用者；追踪关键状态、资源与异步回调；结合配置、错误返回和日志验证运行路径','只顺序阅读文件容易忽略回调和条件编译。调用图要与当前构建配置和真实执行证据结合。','short',2)
add('Use-after-free','定时器回调持有对象指针，退出路径先 free 对象后取消定时器。说明风险及安全顺序。','回调可能访问已释放对象；先阻止新回调并同步等待在途执行结束；再释放对象和依赖资源','仅置退出标志仍可能存在检查与访问间竞态。需要使用 OS 提供的同步取消或引用计数协议。','code',4,codeBlock='stop() {\n  free(ctx);\n  cancel_timer(ctx->timer);\n}',language='c')
add('Polling / IRQ','每 100 μs 轮询状态改为中断通知后，还需验证哪些方面？','中断路由与触发类型；事件丢失、合并及确认顺序；中断负载、处理时延和低功耗唤醒行为','中断可降低空转，但并不自动保证更低最坏时延。应覆盖高事件速率和并发退出路径。','scenario',3)
add('Linker Map','固件构建成功但启动时栈覆盖共享内存，MAP 文件如何帮助定位？','查看段、符号、栈和共享区地址范围；与链接脚本及平台保留区比对；检查加载地址和运行地址是否混淆','链接成功只证明工具规则未报错；若保留区未被准确描述，仍可能生成相互覆盖的映像。','troubleshooting',4)
add('Priority and Blocking','高优先级任务在等待磁盘写入时超时，为什么单纯继续提高优先级未必有效？','瓶颈可能是 I/O、互斥阻塞或设备队列；拆分可界定的实时路径与异步持久化；测量等待原因并分析最坏响应','优先级只能影响可调度 CPU 时间，不能消除外部设备延迟或不受控的持锁时间。','troubleshooting',4)

# Chapter 06: communication concepts and data representation
C=6
mc('Bit / Byte','通常 1 byte 等于多少 bit？','8 bit','byte 通常是 8 bit；在带宽换算中大小写 b 与 B 必须区分。',('1 bit','这混淆了位与字节。'),('10 bit','异步串行帧可能含额外起止位，不改变 byte 的数据位数量。'),('1024 bit','1024 是常见二进制倍率，不是字节位数。'),difficulty=1)
mc('Endianness','同一 16 bit 数值在小端内存中如何排列？','低地址存最低有效字节','字节序决定多字节数值的字节排列；不等于每个字节内部位传输顺序。',('低地址必须存最高有效字节','这是常见大端描述。'),('每个字节都必须逐位反转','字节序变化不是位序反转。'),('只能表示无符号数','有符号数同样有多字节表示。'))
mc('Encapsulation','将 UDP 数据报作为 IP payload，再放入链路帧，属于什么？','协议封装','各层添加自己的控制信息；接收端按层解析和校验，层间长度关系必须一致。',('所有头部都是同一层的重复内容','各层有不同寻址和控制职责。'),('信号去抖','不是物理输入滤波。'),('Flash 擦除','与存储操作无关。'))
mc('PDU / SDU','在发送方向的封装语境中，上层交给本层的用户数据（SDU）与本层封装后产生的数据（PDU），应如何理解？','SDU 是本层服务接收的上层载荷，PDU 是加入本层协议控制信息后的数据单元','术语相对于具体协议层定义；发送方向中，上层交来的数据作为本层 SDU，本层封装生成 PDU，再交给下一层。因而上一层的 PDU 可成为下一层的 SDU；接收方向是按相反顺序解封装，不能把方向混淆。',('SDU 是本层完整封装，PDU 只指未封装的上层载荷','这颠倒了服务数据单元与本层协议数据单元的关系。'),('SDU 与 PDU 在所有协议层都固定为 8 byte','数据长度由具体协议及封装决定，不能把 CAN 的一种数据长度套到所有协议层。'),('只有最底层才有 PDU，上层没有自己的协议数据单元','PDU 是相对于某个协议层的抽象，多层协议各自可定义 PDU。'),fullName='Protocol Data Unit / Service Data Unit',context='分析 UDS 经传输层承载或 UDP 经 IP 封装时，先固定所讨论的层与发送/接收方向，再核对各层载荷和长度，避免把上层消息长度当作下层完整帧长。',mistake='未固定层和方向就说“下层交给本层的数据一定是本层 SDU”，混淆发送封装与接收解封装。',version='1.0.1')
mc('CRC / Authentication','CRC 校验通过，能否证明发送者是可信 ECU？','不能，CRC 主要检测偶然传输错误','攻击者可能重算普通 CRC；发送者认证需要密钥相关机制和相应安全协议。',('能，CRC 就是数字签名','CRC 不具有签名的身份保证。'),('能，只要 CRC 位数大于 8','增加位数不改变缺乏密钥认证这一事实。'),('能，因为错误与攻击没有区别','故障模型与攻击模型不同。'))
mc('Alive Counter','周期报文里的 alive counter 通常能帮助检测什么？','重复、丢失或序列异常，具体按协议定义','计数器需考虑模数、允许跳变和重启同步；它不能单独检测所有内容错误。',('保证传感器数值真实','计数器递增不证明内容准确。'),('保证没有恶意重放','无安全绑定时攻击者可构造计数器。'),('自动修复线束短路','计数器是检测信息，不是物理修复。'))
mc('Signal Age','报文刚被网关转发，载荷时间戳却早于当前 500 ms，何项判断合理？','接收时间新不代表测量数据新','数据年龄应结合采样/生成时间与可接受阈值；网关缓存可能造成新帧携带旧数据。',('只要链路 CRC 正确，数据永不过期','完整性和时效是不同维度。'),('转发会自动更新真实采样时刻','更改传输时刻不能更新历史测量。'),('信号年龄与功能无关','控制可能对数据时效敏感。'),difficulty=3)
mc('Unicast / Multicast','向一个已定义的接收组发送数据，最贴近什么通信方式？','Multicast','组播以组为寻址对象；是否被网络或应用订阅还受具体协议和交换配置影响。',('Unicast','单播针对一个目标。'),('任何意义上的全网广播','广播与指定组播组不相同。'),('只读本地寄存器','不涉及向接收组传输。'))
mc('Jitter','周期期望 10 ms，实际相邻发送间隔为 9、11、10 ms，应关注什么指标？','发送间隔偏离标称周期的抖动','Jitter 的具体统计口径应明确，如峰值偏差或峰峰值；平均周期正常不能说明抖动为零。',('只有总帧数，不必看时间','丢失了时序偏差信息。'),('所有间隔平均 10 ms，因此没有任何抖动','平均值掩盖单次变化。'),('载荷字节序必定错误','时间变化不构成字节序证据。'))
mc('Gateway / Router','IP router 与简单二层 switch 的常见主要区别是什么？','router 根据网络层地址跨网络转发','二层交换通常按 MAC/FDB 转发；实际设备可集成多种功能，不能仅凭盒子名字判定全部能力。',('router 只能传模拟音频','路由器转发网络层数据。'),('switch 永远替应用做诊断会话管理','这不是普通二层交换职责。'),('两者都只看 CRC 决定业务目的地','CRC 用于错误检测，不是完整的寻址信息。'))
add('Communication Contract','【多选】描述周期车速信号应明确哪些？',['A','C'],'缩放/单位决定数值解释，周期/超时/无效值决定时效与失效行为；仅一个变量名不可互操作。','multiple',2,[{'id':'A','text':'单位、factor、offset 和有效范围'},{'id':'B','text':'只要双方都叫 speed 就足够'},{'id':'C','text':'发送周期、超时、无效值和重启策略'},{'id':'D','text':'忽略接收者数据年龄检查'}],{'A':'可避免数值语义错误。','B':'同名不能替代数据契约。','C':'决定何时可信及失效反应。','D':'可能把过期值用于控制。'})
add('Full-duplex','【判断】Full-duplex 表示两个方向可以同时传输，不代表每个方向都有相同的应用有效吞吐。',['A'],'全双工描述方向并行能力；协议开销、流控和应用负载仍决定各方向 goodput。','boolean',1,[{'id':'A','text':'正确'},{'id':'B','text':'错误'}],{'A':'方向并行与有效负载速率是不同指标。','B':'将双工模式与应用带宽混为一谈。'})
add('MSB','对一个 8 bit 无符号二进制数，权值为 2^7 的那个“位”称为 MSB。请将此处 MSB 展开为三个英文单词。',['most significant bit'],'本题明确讨论单个 bit，因此 MSB 是 Most Significant Bit，即最高有效位；8 bit 无符号数中该位权值为 128。若上下文讨论多字节数值中的 byte，MSB 也可能用于 Most Significant Byte，应明确术语粒度。','fill',1,fullName='Most Significant Bit',context='解读 CAN payload 位域或寄存器时，须分别明确位权、字节序与线上位序。本题只询问位权中的最高有效位，不指定字节的排列或发送顺序。',mistake='忽略题干对“位”的限定，回答 Most Significant Byte；或把最高有效位与小端数据的最低地址字节混为一谈。',version='1.0.1')
calc('Hex Conversion','十六进制 0x2A 对应十进制多少？',42,'0x2A = 2×16 + 10','高位 2 表示两个 16，A 表示 10，合计 42；不是把十六进制字符当十进制拼接。')
calc('Signal Scaling','教学信号 raw=1234，factor=0.1，offset=−40，physical=raw×factor+offset。物理值多少？',83.4,'physical = 1234×0.1−40','先缩放得到 123.4，再加偏移 −40，结果 83.4；单位应由接口定义提供。')
calc('Goodput','教学链路每秒发 1000 个帧，每帧总长 100 byte，其中有效载荷 60 byte，不计帧外间隔。应用 goodput 多少 kbit/s？',480,'G=1000×60×8/1000','有效载荷每秒 60000 byte，即 480000 bit/s=480 kbit/s；总帧字节速率为 800 kbit/s，二者不同。','kbit/s')
add('Signed Decode','8 bit 二进制补码 0xF6 表示的有符号数是多少？解释步骤。','无符号值为 246；符号位为 1，按 246−256 得 −10；位宽固定为 8 bit','同一位模式的数值取决于有符号/无符号和位宽。不能看到 F6 就默认是温度或故障码。','short',2)
add('Little-endian Decode','教学 16 bit unsigned 小端信号的两个字节是 34 12。给出 raw 数值及公式。','raw=0x1234=4660；raw=0x34+(0x12<<8)；无符号且忽略缩放','首字节是最低有效字节。注意字节内位序不因小端而反转。','can',3,traceData='Payload bytes: 34 12',calculationFormula='raw = byte0 + 256×byte1')
add('Timeout Recovery','信号超时后第一次收到帧就立即清除故障，可能遗漏什么验证？','核查新帧有效性与数据年龄；核查计数器/E2E 与重启同步；按项目恢复条件决定是否需要连续有效样本','“有帧”不能替代“数据可用”。恢复条件要与检测条件一起定义，避免在噪声边缘抖动。','scenario',3)
add('Serialization Padding','直接把 C struct 内存复制到网络，为什么跨编译器或平台可能失败？','结构体可能含 padding 和不同对齐；多字节字节序与类型宽度可能不同；应定义显式线格式并逐字段编码','本机 ABI 不是网络协议。编码与解码应有固定长度、字节序、范围及版本，并用已知向量验证。','code',3,codeBlock='struct Msg { uint8_t id; uint32_t value; };\nsend(sock, &msg, sizeof(msg), 0);',language='c')
add('Checksum Scope','某帧链路 FCS 正确但应用解析报字段长度非法，二者矛盾吗？','不矛盾；FCS 主要说明链路传输位模式通过该校验；发送者也可能构造语义错误或版本不兼容的数据','应按层检查。载荷长度、类型和业务有效性需要上层验证，不能用链路校验结果替代。','troubleshooting',3)
add('Publish / Subscribe','订阅成功但长时间没有事件，为什么不能立即认为网络断开？','服务可能按变化触发而非周期发送；订阅租期和事件组可能不匹配；需核对事件触发条件及发布者日志','通信范式只规定交互方式，具体发送条件和超时语义仍由接口规定；先确定期望再下结论。','scenario',3)
add('Communication Matrix','通信矩阵中一个信号被两 ECU 用同一 ID 不同字节序发送，会有什么问题？','接收者可能无法区分来源并交替得到不同语义；应明确每个报文的发送责任和布局；用总线抓包及配置对照定位','协议 ID、信号定义和发送节点是整套契约。不可只修改一端的解码脚本掩盖系统配置冲突。','troubleshooting',4)
add('Invalid Value','若 0xFFFF 保留为 SNA，而接收端先按 factor/offset 换算再限幅，会有什么风险？','SNA 可能被变成看似合理的最大物理值；应先判定保留/无效编码再换算；将有效性随数据传播到使用者','无效编码属于协议语义，不是普通超范围测量。限幅不能替代有效性处理。','code',3,codeBlock='raw = 0xFFFF;\nphysical = clamp(raw * factor + offset, min, max);',language='c')
add('Bandwidth Budget','为什么平均总线负载 30% 仍不能证明每个控制报文都满足最坏时延？','突发、高优先级竞争和队列调度会集中占用链路；应分析周期、突发上界、优先级和最大帧阻塞；验证最坏组合','平均量掩盖短时间拥塞。需要根据实际介质访问与调度模型计算端到端时延。','short',4)

# Chapter 07: CAN, CAN FD and LIN
C=7
mc('CAN Controller / Transceiver','CAN controller 与 transceiver 的典型分工是什么？','controller 处理协议位流/帧，transceiver 对接总线电气信号','控制器与收发器是不同功能块，可能集成在不同芯片；软件发送成功不代表外部电气路径正确。',('transceiver 专门解析 OEM 的 DTC 业务含义','业务诊断在更高层。'),('controller 就是双绞线连接器','控制器是协议功能，不是连接器。'),('两者都只负责供电稳压','稳压属于电源电路。'),difficulty=1)
mc('CAN Arbitration','两个标准 CAN 数据帧同时参与仲裁，ID 分别 0x120 和 0x123。谁先获总线？','0x120','同格式仲裁中逐位比较，显性 0 压过隐性 1；0x120 在首次不同位发送显性位并继续。',('0x123','同格式下不能把大数值当作更高优先级。'),('两帧数据必然相互损坏','正常仲裁是非破坏性的，输方停止发送并等待。'),('先看载荷第一字节大小','载荷不参与标识符仲裁。'),difficulty=2)
mc('CAN ACK','发送端观察到 ACK slot 被置显性，能直接证明什么？','至少一个其他节点正确接收了该帧','ACK 是链路层接收确认；不证明目标应用已处理，更不等于 UDS 正响应。',('指定应用已执行控制命令','ACK 不包含应用执行结果。'),('所有 ECU 都已成功保存数据','不能据此证明全部节点或持久化。'),('诊断服务一定返回 positive response','诊断结果属于更高协议层。'))
mc('CAN Identifiers','标准帧与扩展帧的标识符位数分别是多少？','11 bit 和 29 bit','标识符位宽与 payload 长度不同；不能把 29 bit 当成数据字节数。',('8 bit 和 64 bit','8/64 常见于数据长度上限，不是 ID 位宽。'),('16 bit 和 32 bit','不是 CAN 标准/扩展标识符宽度。'),('两者都固定为 6 byte MAC','CAN ID 不是 Ethernet MAC。'),difficulty=1)
mc('CAN FD DLC','CAN FD 的 DLC=9 对应多少 byte 数据字段？','12 byte','CAN FD DLC 0–8 直接映射，9 开始采用离散长度；不能将 DLC 字段简单当字节数。',('9 byte','CAN FD 不采用 9→9 映射。'),('16 byte','16 byte 对应 DLC=10。'),('64 byte','64 byte 对应 DLC=15。'),references=[dict(title='Kvaser: CAN FD DLC table',url='https://kvaser.com/about-can/can-fd-2/')])
mc('BRS','CAN FD 中 BRS=1 的含义最接近哪项？','允许按配置在帧内切换到数据阶段位率','仲裁和数据阶段可用不同位率；实际速率必须由全网及硬件共同配置，不由 BRS 单独给出数值。',('标识符立即变成 64 bit','ID 格式不是由 BRS 定义。'),('强制所有网络使用 8 Mbit/s','位率是配置参数，不是通用固定值。'),('关掉所有 CRC 检查','BRS 不表示取消错误校验。'),fullName='Bit Rate Switch')
mc('Error Passive','当 TEC=128、REC=0 且未达到 bus-off 条件时，节点属于哪个错误状态？','Error Passive','任一错误计数达到 128 即进入 Error Passive；Bus-off 由 TEC 超过 255 触发。',('Error Active','TEC 已达到被动错误门限。'),('Bus-off','TEC 128 尚未达到超过 255 条件。'),('必定永久断电','错误状态不等同于电源状态。'))
mc('Bus-off','以下哪一条件直接对应传统 CAN bus-off 门限？','TEC > 255','Bus-off 与发送错误计数门限相关；REC 高不能直接当作 bus-off 判定，恢复还需区分协议与软件策略。',('REC=128 即必然 bus-off','REC 达门限可导致 Error Passive，非该 bus-off 条件。'),('CAN ID 大于 0x700','ID 数值不决定错误封锁状态。'),('应用超时一次','应用超时不是 controller bus-off 计数条件。'))
mc('CAN Bit Stuffing','在 Classical CAN 采用动态位填充的区段，连续发送五个相同位后应如何处理？','插入一个相反位','填充提供边沿并帮助检错；该规则有适用区段，不能无条件套到整帧所有固定字段或 CAN FD CRC 细节。',('删除五个位以压缩','接收端将无法保留原始数据。'),('插入一个相同位','会继续加长同极性序列。'),('立即宣布应用诊断失败','填充是正常编码行为，不等同于业务错误。'))
mc('LIN Schedule','LIN commander 的 schedule table 主要决定什么？','何时发送各帧 header 以组织总线通信','LIN 由 commander 调度 header，response 按帧定义由相应进程提供；不同于 CAN ID 竞争仲裁。',('所有 responder 同时无限竞争 ID','这是将 CAN 介质访问套到 LIN。'),('CPU 虚拟内存页表','不是内存映射表。'),('以太网 VLAN 的 PCP 位','不是 Ethernet 帧字段。'),references=[dict(title='Microchip: LIN commander and responder',url='https://onlinedocs.microchip.com/oxy/GUID-D6315DA4-4399-4D39-80F4-F1F66A173640-en-US-4/GUID-3C5E0112-DE30-4F38-A65C-84B378E658CE.html')])
add('CAN Physical Debug','【多选】高速 CAN 间歇误码，应收集哪些证据？',['B','D'],'差分波形与错误状态可定位电气/位时序问题；应同时保存配置、拓扑与事件时间。','multiple',3,[{'id':'A','text':'只看应用界面是否刷新'},{'id':'B','text':'CAN_H/CAN_L 波形、端接与支线拓扑'},{'id':'C','text':'假定所有 bitrate 相同即可忽略 sample point'},{'id':'D','text':'TEC/REC、错误帧和控制器位时序配置'}],{'A':'界面仅是最终现象。','B':'物理证据影响信号完整性。','C':'采样位置和传播预算也影响通信。','D':'错误演化和配置可建立故障相关性。'})
add('CAN FD Remote Frame','【判断】CAN FD 数据帧可像 Classical CAN 一样使用 RTR 发出 remote frame。',['B'],'CAN FD 不采用 Classical CAN remote frame 机制；请求/响应通常由高层协议定义。','boolean',2,[{'id':'A','text':'正确'},{'id':'B','text':'错误'}],{'A':'将 Classical CAN 的 RTR 用法直接移植到 CAN FD。','B':'需区分两种帧格式及其控制字段。'},references=[dict(title='Kvaser: CAN FD protocol',url='https://kvaser.com/can-fd-protocol-tutorial/')])
add('DLC','DBC 是用来描述 CAN 报文与信号的数据库格式。填写术语 DLC 的英文全称。',['data length code'],'DLC 是 Data Length Code；DBC 中的信号布局、factor、offset 与 DLC 不是同一个概念。','fill',1,fullName='Data Length Code')
calc('CAN Bit Timing','教学控制器时钟 80 MHz，BRP=8，每位 20 TQ，约定 TQ=BRP/fclk。bitrate 多少 kbit/s？',500,'bitrate = 80×10^6/(8×20)','80 MHz/(8×20)=500000 bit/s=500 kbit/s；实际寄存器编码可能是值减一，需按控制器手册转换。','kbit/s')
calc('CAN Sample Point','教学位时序：SyncSeg=1 TQ，TSEG1=15 TQ，TSEG2=4 TQ。采样点百分比是多少？',80,'SP = (1+15)/(1+15+4)×100%','采样发生在 TSEG1 末尾，前 16 TQ 占总 20 TQ，得到 80%；不能把 TSEG1 单独除以总长度。','%')
calc('CAN Bus Load','教学模型：每帧固定占 130 bit（已含本题约定的全部开销），每秒 1000 帧，位率 500 kbit/s。总线负载百分比多少？',26,'Load = 130×1000/500000×100%','占用 130000 bit/s，除以 500000 bit/s 得 26%；真实帧长受格式、填充和错误重发影响，不能固定套用 130 bit。','%')
add('DBC Signed Decode','教学 DBC：起始 bit=0、16 bit、Intel、signed、factor=0.1、offset=0。payload 前两 byte 为 9C FF。物理值是什么？','小端 raw=0xFF9C；16 bit 补码为 65436−65536=−100；physical=−100×0.1=−10','先按字节序提取，再按位宽做符号扩展，最后缩放；交换这些步骤可能导致巨大正值。','can',3,traceData='ID 0x321  DLC 8  DATA 9C FF 00 00 00 00 00 00',calculationFormula='physical = signed16(0xFF9C) × 0.1')
add('CAN Arbitration Trace','同一总线上标准数据帧 0x100、0x101 同时起发，0x101 输了仲裁但没有错误帧。解释为何正常。','首次不同标识符位上 0x100 发显性 0，0x101 发隐性 1；0x101 检测到显性后退出并转接收；这不是位错误而是正常仲裁','仲裁输方延后发送且不会破坏胜方帧。应用若需要最坏时延保证，应分析优先级竞争而非统计为总线误码。','can',3,traceData='simultaneous pending standard DATA IDs: 0x100, 0x101')
add('Termination Diagnosis','教学高速线性 CAN：两端各 120 Ω，其余无明显并联通路。断电测 CAN_H 到 CAN_L 为约 120 Ω，优先怀疑什么？','一个端接缺失或连接被断开；分别隔离端点测量并检查线束；先确认断电和其他通路，不能仅凭一次读数断言故障位置','两只 120 Ω 并联应约 60 Ω；测得 120 Ω 提供线索而非定位结论。测量条件和拓扑必须与题设一致。','troubleshooting',3)
add('Bus-off Recovery Policy','控制器已满足协议恢复条件，但应用仍不允许通信，这一定是缺陷吗？','不一定；软件可能按项目策略限制重启次数或等待许可；核查 controller 状态、驱动 restart 策略与系统恢复需求','协议允许重入不等于软件必须立即重启。区分物理故障解除、控制器恢复和应用重新请求通信。','scenario',4,references=[dict(title='Linux: SocketCAN restart behavior',url='https://www.kernel.org/doc/html/latest/networking/can.html')])
add('SocketCAN Loopback','本机 candump 看到了自己发送的帧，是否足以证明外部目标 ECU 已接收？','不足以；SocketCAN 可能提供本地回环；需结合发送完成、总线抓包、ACK 与目标应用响应分层验证','本地观测和远端接收是不同证据。不能根据软件回环宣称物理线束、收发器或目标业务工作正常。','troubleshooting',3,references=[dict(title='Linux: SocketCAN local loopback',url='https://www.kernel.org/doc/html/latest/networking/can.html')])
add('CAN FD Mixed Network','在存在不支持 CAN FD 的 Classical CAN controller 的网络中直接启用 FD 帧，为什么可能失败？','传统节点可能将 FD 格式解释为错误并发错误帧；需核查全网节点及 FD-tolerant 能力；使用受控分网、网关或经过验证的兼容方案','CAN FD 控制器能发 Classical CAN 不代表任意传统节点能容忍 FD 帧。收发器带宽和位时序也需检查。','scenario',4,references=[dict(title='Kvaser: CAN FD migration',url='https://kvaser.com/about-can/can-fd-2/')])
add('Restbus Simulation','只模拟固定周期正常报文，为什么不足以验证 ADCU 的通信恢复？','缺少启动延迟、超时和无效值；缺少错误计数器、状态转换及总线负载边界；应基于接口和故障需求设计可重现扰动','Restbus 应重现相关环境行为，而非仅让 DUT 的输入一直正常。恢复验证需要有明确注入和预期结果。','short',3)
add('Bit Stuffing Exercise','教学动态填充区段初始无历史位，原始片段 000000。写出填充后片段并解释。','0000010；前五个 0 后插入 1，第六个原始 0 接着发送；填充位不属于应用 payload','这里只练习该局部区段，不包含 CAN FD CRC 的固定填充、帧边界或完整帧 CRC。接收端按相同规则去填充。','can',3,traceData='Original data bit fragment: 000000')
add('LIN Checksum Version','LIN 抓包中数据相同，某些 ID 的 checksum 算法却不同。如何避免误报？','核对 LIN 版本、帧 ID 类型与 LDF 配置；区分 classic 仅数据与 enhanced 含 PID 的算法及适用例外；使用已知向量验证工具配置','不能给全部帧统一套用 enhanced checksum，诊断帧等情况需按适用规范处理；先确认配置再判断 ECU 故障。','troubleshooting',4,references=[dict(title='Microchip: LIN checksum modes',url='https://onlinedocs.microchip.com/oxy/GUID-D6315DA4-4399-4D39-80F4-F1F66A173640-en-US-4/GUID-3C5E0112-DE30-4F38-A65C-84B378E658CE.html')])

def write_all():
    out=ROOT/'data'/'chapters'
    out.mkdir(parents=True,exist_ok=True)
    for ch,rows in BANK.items():
        assert len(rows)==25,(ch,len(rows))
        for i,q in enumerate(rows):
            q['relatedQuestionIds']=[rows[(i+1)%len(rows)]['id']]
        merge_batch(out/f'ch{ch:02}.json', rows)
    print({f'ch{k:02}':len(v) for k,v in BANK.items()})

if __name__=='__main__':
    write_all()
