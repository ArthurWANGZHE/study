"""Original authored seed records for chapters 08–14; materializes the documented schema."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bank_io import merge_batch

ROOT = Path(__file__).resolve().parents[1]
BANK = {}
REF = {
 8: ('IETF RFC 9293: TCP', 'https://www.rfc-editor.org/rfc/rfc9293.html'),
 9: ('AUTOSAR SOME/IP Protocol R21-11', 'https://www.autosar.org/fileadmin/standards/R21-11/FO/AUTOSAR_PRS_SOMEIPProtocol.pdf'),
 10: ('AUTOSAR Classic Platform architecture', 'https://www.autosar.org/standards/classic-platform'),
 11: ('AUTOSAR CAN Network Management R22-11', 'https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_CANNetworkManagement.pdf'),
 12: ('AUTOSAR Diagnostic Communication Manager R22-11', 'https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_DiagnosticCommunicationManager.pdf'),
 13: ('Linux ISO 15765-2 documentation', 'https://docs.kernel.org/networking/iso15765-2.html'),
 14: ('MCUboot image design', 'https://docs.mcuboot.com/design.html'),
}
EXTRA = {
 'sd':('AUTOSAR SOME/IP-SD R22-11','https://www.autosar.org/fileadmin/standards/R22-11/FO/AUTOSAR_PRS_SOMEIPServiceDiscoveryProtocol.pdf'),
 'ipv4':('IETF RFC 791: Internet Protocol','https://www.rfc-editor.org/rfc/rfc791.html'),
 'arp':('IETF RFC 826: ARP','https://www.rfc-editor.org/rfc/rfc826.html'),
 'udp':('IETF RFC 768: UDP','https://www.rfc-editor.org/rfc/rfc768.html'),
 'doip':('AUTOSAR Diagnostic over IP R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_DiagnosticOverIP.pdf'),
 'adaptive':('AUTOSAR Adaptive software architecture R22-11','https://www.autosar.org/fileadmin/standards/R22-11/AP/AUTOSAR_EXP_SWArchitecture.pdf'),
 'mcal':('TI MCAL overview','https://software-dl.ti.com/mcu-plus-sdk/esd/PLATFORM_SW_MCAL/AM62xx/11.00.00.03/overview_of_mcal.html'),
}

def base(c,topic,q,answer,ex,context,trap,level=2,kind='short',ref=None,**extra):
    a=BANK.setdefault(c,[]); n=len(a)+1; cid=f'ch{c:02}'
    refs=[REF[c]] if ref is None else [EXTRA.get(ref,ref)]
    row=dict(id=f'{cid}-{n:03}',chapterId=cid,subchapterId=f'{cid}-s{min(3,(n-1)//9+1)}',
      knowledgePointIds=[topic],type=kind,difficulty=level,title=topic,question=q,options=[],
      correctAnswers=[str(answer)],explanation=ex,optionExplanations={},engineeringContext=context,
      commonMistakes=[trap],terminology=[dict(term=topic,fullName=topic,definition=ex.split('。')[0]+'。')],
      references=[dict(title=t,url=u) for t,u in refs],relatedQuestionIds=[],tags=[topic,'ADCU'],
      estimatedTime=120 if kind not in ['single','multiple','boolean'] else 60,version='1.0.0',verificationStatus='verified')
    row.update(extra); a.append(row); return row

def single(c,t,q,correct,wrong,ex,ctx,trap,level=2,ref=None):
    r=base(c,t,q,correct,ex,ctx,trap,level,'single',ref)
    pairs=[(correct,ex)]+wrong
    shift=(len(BANK[c])-1)%4; pairs=pairs[shift:]+pairs[:shift]
    r['options']=[dict(id=chr(65+i),text=x[0]) for i,x in enumerate(pairs)]
    r['optionExplanations']={chr(65+i):x[1] for i,x in enumerate(pairs)}
    r['correctAnswers']=[chr(65+i) for i,x in enumerate(pairs) if x[0]==correct]

def multi(c,t,q,items,ex,ctx,trap,level=3,ref=None):
    r=base(c,t,q,'',ex,ctx,trap,level,'multiple',ref)
    r['options']=[dict(id=chr(65+i),text=x[0]) for i,x in enumerate(items)]
    r['correctAnswers']=[chr(65+i) for i,x in enumerate(items) if x[1]]
    r['optionExplanations']={chr(65+i):x[2] for i,x in enumerate(items)}

def boolean(c,t,q,ans,ex,ctx,trap,level=2,ref=None):
    r=base(c,t,q,'A' if ans else 'B',ex,ctx,trap,level,'boolean',ref)
    r['options']=[dict(id='A',text='正确'),dict(id='B',text='错误')]
    r['optionExplanations']={'A':ex if ans else '该断言不成立。'+ex,'B':ex if not ans else '否定该断言会忽略：'+ex}

def calc(c,t,q,num,formula,ex,ctx,trap,ref=None):
    return base(c,t,q,num,ex,ctx,trap,3,'calculation',ref,numericAnswer=num,tolerance=0.001,calculationFormula=formula)

def essay(c,t,q,ans,points,ctx,trap,level=3,kind='short',ref=None,**extra):
    return base(c,t,q,ans,ans,ctx,trap,level,kind,ref,scoringRubric=points,**extra)

# 08 Automotive Ethernet — independent protocol and integration problems.
single(8,'TCP byte stream','应用连续 send 两次各 100 字节，接收端一次 recv 得到 200 字节，最准确的解释是？','TCP 提供字节流，不保留应用消息边界', [('TCP 丢失一个报文头','recv 返回长度不能证明协议头丢失。'),('以太网 PHY 把两个 IP 地址合并','PHY 不处理应用消息边界和 IP 地址。'),('recv 一定应与 send 一一对应','TCP API 不承诺调用次数对应。')], '应用必须定义长度字段、分隔符或固定长度来重建消息。一次 recv 可以包含多个应用消息，也可以只包含半个消息。','DoIP 接收循环必须缓存并按长度拆包。','把 TCP segment、recv 和应用消息视作同一个边界。')
single(8,'ARP / Address Resolution Protocol','同一 IPv4 子网内首次向已知 IP 的 ECU 发包，需要查找目标 MAC，使用什么协议？','ARP', [('DNS','DNS 把名称映射到地址，不解析链路层邻居 MAC。'),('UDS','UDS 提供诊断服务，不做邻居地址解析。'),('PTP','PTP 用于时钟同步，不解析 IP 到 MAC。')], 'ARP 在本地链路解析 IPv4 地址到硬件地址。跨网段时解析下一跳网关的 MAC，而非远端终点的 MAC。','区分网关 ARP 失败和目标诊断服务未启动。','以为每一跳都使用最终目标 MAC。',1,'arp')
single(8,'TCP SYN sequence','客户端 SYN 的 Seq=100，服务器正常 SYN+ACK 中对应 ACK 应为多少？','101', [('100','SYN 本身占用一个序号。'),('200','不能按任意数据长度推算尚未发送的数据。'),('0','ACK 不是总固定为零。')], 'SYN 消耗一个序列号，所以对 Seq=100 的 SYN 确认为 101。实际初始序号并不是标准规定的固定 100。','抓包确认握手与丢包重传。','忽略 SYN/FIN 在序号空间的占用。')
single(8,'UDP datagram','哪种表述准确描述 UDP 本身？','保留数据报边界，但不保证送达与顺序', [('自动保证可靠且按序交付','UDP 没有 TCP 的可靠重传与排序机制。'),('自动为应用建立安全会话','UDP 本身不提供认证加密。'),('不含端口字段','UDP 头包含源端口和目的端口。')], 'UDP 是数据报传输协议。应用若需要丢包检测、时序约束或可靠交付，需另行设计相应机制。','SOME/IP over UDP 的超时与丢包处理。','把 UDP checksum 当成交付保证。',1,'udp')
single(8,'IPv4 gateway','主机 192.0.2.10/24 发往 198.51.100.20，下一跳 MAC 通常属于谁？','配置的本地默认网关', [('最终远端服务器','远端服务器不在本地二层广播域。'),('DNS 服务器','DNS 不是所有流量的默认转发设备。'),('任意广播 MAC','普通单播 IP 流量不会始终以广播 MAC 发送。')], 'IP 目的地址仍为远端地址，本地链路目的 MAC 指向下一跳路由器。例子使用文档地址，不代表量产 ECU 地址。','分析路由正确但 ARP 无响应的诊断连接。','混淆端到端 IP 地址和逐跳 MAC 地址。',2,'ipv4')
single(8,'TCP receive window','TCP 接收窗口主要向发送端表达什么？','接收端当前可接收的数据空间', [('以太网物理速率','窗口大小不是 PHY 速率。'),('应用业务成功码','TCP 不理解 UDS 业务语义。'),('诊断服务安全等级','TCP 窗口不表示 SecurityAccess 状态。')], '接收窗口用于流量控制，避免发送方淹没接收缓冲区；它与拥塞控制窗口不是同一变量。','刷写期间 Zero Window 可提示接收处理或缓冲压力。','把接收窗口和拥塞窗口混为一谈。')
single(8,'ICMP vs TCP service','Ping 成功但 TCP 连接诊断端口被拒绝，最合理判断是？','IP 可达不等于目标 TCP 服务正在监听', [('网线一定断开','既然 ICMP 有响应，不能直接断言链路断开。'),('UDS 已返回肯定响应','ICMP 并非 UDS 应用响应。'),('所有端口必然开放','主机可按端口独立监听或过滤。')], 'Ping 只验证特定 ICMP 交互。TCP RST、超时和 TLS 错误需要分别分析监听、访问策略和服务启动状态。','DoIP 故障分层定位。','用 Ping 成功替代应用协议验证。',3)
single(8,'TCP checksum','抓包显示发送方向 checksum incorrect，但对端正常接收，优先排查什么？','抓包点与网卡 checksum offload', [('立刻认定线上每包损坏','主机抓包可能发生在硬件填入校验和之前。'),('忽略所有接收校验错误','真正线上错误仍需验证。'),('直接关闭诊断安全认证','认证与 TCP offload 并非同一问题。')], '主机在网卡完成 checksum offload 前捕获的报文可能显示未计算校验和。用外部抓包或关闭 offload 的对照实验区分观察伪象和真实错误。','避免误判以太网硬件质量。','未说明抓包位置就把 Wireshark 红字作为根因。',4)
multi(8,'Ethernet layered diagnosis','链路 Up 但无法建立 TCP，哪些证据有助于继续缩小范围？（多选）',[('检查本机地址/掩码/路由',True,'错误路由可使流量根本不走目标接口。'),('检查 ARP 请求及回复',True,'邻居解析可验证本地下一跳可达性。'),('检查 SYN、SYN+ACK、RST',True,'握手轨迹区分拒绝、丢包和正常建立。'),('仅凭 Link Up 判定 UDS 故障',False,'Link Up 只说明链路层部分状态，不能排除 IP/TCP 问题。')], '分层记录 PHY、二层邻居、IP 路由与 TCP 握手，不跳过尚无证据的层。','ADCU 冷启动网络联调。','把 Link Up 等同于端到端服务可用。')
multi(8,'UDP application resilience','周期 UDP 状态报文要检测旧数据，哪些设计有帮助？（多选）',[('应用计数器',True,'可检测跳号和部分乱序，但要定义回绕规则。'),('接收时间与超时规则',True,'可发现长时间无新数据。'),('配置数据有效性状态',True,'可区分数值有效和不可用。'),('只依赖以太网 FCS 就能检出陈旧数据',False,'FCS 检测位错误，不提供业务新鲜度语义。')], '完整性、顺序和新鲜度是不同维度；教学方案仍需定义计数器回绕、重启和时钟边界。','感知状态经以太网跨 ECU 传输。','把传输校验等同于端到端新鲜度。',3,'udp')
boolean(8,'TCP ACK semantics','TCP ACK 已确认诊断请求的所有字节，足以证明 ECU 已成功执行诊断服务。',False,'TCP ACK 证明传输层接收进度，不证明诊断应用接收、授权或执行成功；还需检查 UDS 响应。','刷写成功判据分层。','把 TCP ACK 当成 UDS 肯定响应。')
boolean(8,'IPv4 same subnet','在本题无策略路由、无代理 ARP 的普通直连 /24 网络中，192.0.2.10 与 192.0.2.20 可以直接做邻居解析。',True,'两者与 255.255.255.0 按位与均得到 192.0.2.0，不必经默认网关转发。实际配置冲突仍可能导致通信失败。','教学子网判断。','只比较地址最后一段而不看掩码。',2,'ipv4')
calc(8,'IPv4 /26 host count','普通 IPv4 /26 子网，排除网络地址和定向广播地址，可用主机地址有多少？仅输入数量。',62,'2^(32-26)-2','主机位为 6，地址总数为 64，普通 /26 网络保留首尾两个地址，剩余 62。此公式不能机械用于 /31 点对点链路。','规划测试台架地址池。','把所有前缀长度都套用减二规则。','ipv4')
calc(8,'TCP payload ACK','已建立连接中，连续数据段 Seq=1000、负载 320 字节、无 SYN/FIN，且无缺口，累计 ACK 应为多少？',1320,'ACK=Seq+payloadBytes','TCP ACK 表示接收方期望的下一个序号；1000 到 1319 共 320 字节，下一序号是 1320。','抓包核对数据确认范围。','把 ACK 写为最后一个已收字节序号。')
essay(8,'VLAN isolation','两个 ECU 地址在同一子网，分别接交换机 VLAN 10 和 VLAN 20 的 access port。无路由时为何 ARP 失败？','地址相同子网不代表同一二层域。ARP 广播通常只在所属 VLAN 中转发；需核对 VLAN 成员、PVID、tag/untag 规则，再决定是否需要受控的三层连接。',['指出广播域分隔','核对端口 VLAN 配置','说明无路由时不能跨域'],'交换机配置教学案例，VLAN 号为假设。','通过给主机加更多 IP 来掩盖 VLAN 配置问题。',3,'scenario',ref=('Linux bridge VLAN filtering','https://docs.kernel.org/networking/bridge.html'))
essay(8,'FDB learning','抓到交换机端口 A 发来源 MAC=X 的帧。交换机学习什么信息？未知目的单播通常如何处理？','学习源 MAC X 到入口端口 A 的映射，并关联 VLAN。目的 MAC 未命中时，通常在同 VLAN 允许转发的端口泛洪，排除入口；安全策略可限制这种行为。',['学习源地址而非目的地址','说明 VLAN 作用域','说明未知单播与策略限制'],'调试抓包看见多份未知单播。','以为交换机通过查看 IP 路由学习二层 FDB。',2,ref=('Linux bridge documentation','https://docs.kernel.org/networking/bridge.html'))
essay(8,'MTU vs application size','DoIP 应用消息长 8 KiB，接口 MTU 1500，是否必须把接口 MTU 调到 8 KiB？','不必。TCP 可把字节流分段为适合路径的数据段，接收端应用按 DoIP 长度字段重组。需避免以 recv 大小作消息边界，并控制缓冲区上限和超时。',['TCP 分段','应用按协议重组','边界与资源限制'],'大镜像传输。','把应用消息大小等同于单个 Ethernet 帧大小。')
essay(8,'PTP timestamp bias','时间同步偏差随负载增加。为什么只比较应用日志时间不足以定位 PTP 问题？','应用时间戳含调度和队列延迟，可能与硬件报文时间戳使用不同时间域。应核对硬件/软件时间戳路径、主时钟选择、链路不对称及负载下队列变化，用同一时基对齐证据。',['区别时间戳位置','检查时钟域/主时钟','提出负载对照'],'传感器时间同步联调。','把日志打印时刻当成报文上线路径的精确时刻。',4,ref=('Linux timestamping documentation','https://docs.kernel.org/networking/timestamping.html'))
essay(8,'100BASE-T1 PHY role','100BASE-T1 链路训练失败时，为何应检查双方 PHY 的 master/slave 配置，而不是先改 TCP 端口？','PHY 链路训练在 TCP 之下。先核对器件资料、主从角色、时钟、电缆/连接器与链路状态寄存器，待物理链路稳定后再检查 IP 和端口；具体自动协商能力以 PHY 型号为准。',['分层定位','主从/时钟/线缆','平台特性不能泛化'],'板间单对以太网 bring-up。','以为更改 UDP/TCP 端口能修复物理训练。',3,ref=('TI DP83TC811-Q1 product documentation','https://www.ti.com/product/DP83TC811-Q1'))
essay(8,'TCP retransmission evidence','抓包发现大量重复 ACK，可以直接断言 ECU PHY 损坏吗？给出排查证据。','不能。丢包、乱序、镜像丢包和接收端行为均可产生类似迹象。对比双端序列号、接口丢包/错误计数、交换机队列和带宽，并在同一时基下定位首次缺口。',['不把现象等同根因','双端序列号证据','接口与队列计数'],'ADCU 大流量回灌测试。','看到重传即更换 PHY。',4,'troubleshooting')
essay(8,'Port mirroring limitations','镜像口 1 Gbit/s，同时汇聚多个 1 Gbit/s 端口，抓包里丢帧是否代表业务链路一定丢帧？','不能。镜像出口可能过订阅，复制流量先在观测路径丢失。检查镜像带宽、SPAN 方向和交换机计数，缩小镜像范围或使用足够带宽的 TAP 进行对照。',['镜像口过订阅','观测路径与业务路径区别','可验证对照方案'],'多摄像头流量抓包。','未检查观测链路容量就计算业务丢包率。',4)
essay(8,'Ethernet packet analysis','教学抓包：ARP who-has 192.0.2.1 tell 192.0.2.10 重复出现，没有 ARP reply，也没有 SYN 上线。应先检查什么？','优先检查下一跳 IP 是否正确、网关供电/接口、VLAN 与本地掩码路由。邻居 MAC 尚未获得，TCP SYN 可能仍在主机队列；此时直接调整 UDS 超时缺乏依据。',['识别 ARP 阶段阻塞','列出下一跳/VLAN证据','避免跨层猜测'],'示例地址仅供教学。','将尚未发出的 SYN 超时解释为 ECU UDS 不支持。',3,'ethernet','arp',packetData='ARP: who-has 192.0.2.1 tell 192.0.2.10\nARP: no reply')
essay(8,'IPv6 scope','链路本地 IPv6 地址 fe80::1 在不同接口都存在时，连接为何可能需要接口 scope？','链路本地地址仅在相应链路内有效，同一数值可在不同链路复用。接口索引或 zone 标识消除目标链路歧义；不能把链路本地地址当作可经普通路由跨网访问的全局地址。',['地址作用域','接口 zone 区分','不能默认跨网路由'],'多网卡台架工具。','认为 IPv6 地址字符串天然全局唯一。',2,ref=('IETF RFC 4007 IPv6 scoped address architecture','https://www.rfc-editor.org/rfc/rfc4007.html'))
essay(8,'Network recovery requirement','把“网络恢复应很快”改写为可验证的需求，应明确什么？','定义故障类型、恢复触发事件、链路/IP/服务各自的可用判据、计时起止点、上限、重试预算和失败反应。数值由项目分析确定，并为拔线、交换机重启、服务重启分别编写测试。',['触发与状态判据','计时/失败边界','区分故障与测试场景'],'ADCU 以太网恢复需求评审。','用一个未定义起点的“恢复时间”覆盖所有协议层。',4,'requirement')
essay(8,'EtherType and IP protocol','Ethernet EtherType=0x0800 与 IPv4 Protocol=6 分别表达什么？','0x0800 表明以太网负载为 IPv4；IPv4 Protocol=6 表明其上层为 TCP。两个字段位于不同封装层，TCP 目的端口还需要进一步解析才能判断候选应用服务。',['正确识别两层字段','按封装逐层解析','端口不等于服务执行成功'],'原始报文解析。','把 EtherType 直接解释成 TCP 端口。',2,'ethernet','ipv4',packetData='EtherType: 0800\nIPv4 Protocol: 06')

# 09 SOME/IP and service discovery.
single(9,'SOME/IP Message ID','SOME/IP Message ID 由哪两个标识组成？','Service ID 与 Method/Event ID',[('Client ID 与 Session ID','这两个字段构成 Request ID。'),('源 MAC 与目的 MAC','MAC 属于以太网层。'),('VID 与 PCP','这两个属于 VLAN 标签。')],'Message ID 用于定位服务中的方法或事件；Request ID 用于关联请求实例，两者用途不同。','查找错误服务路由。','把 Message ID 与 Request ID 互换。',1)
single(9,'SOME/IP Length','SOME/IP 负载为 20 字节，固定头 16 字节，Length 字段应为？','28',[('20','Length 还覆盖从 Request ID 开始的 8 字节固定头尾部。'),('36','36 是包含完整固定头的消息总长度。'),('16','固定头大小并不等于本报文 Length。')],'Length=8+payload，故为 28；消息总字节数=8+Length=36。此题无额外 E2E 头或 TP 扩展。','实现接收长度校验。','把 Length 当成仅负载长度。')
single(9,'SOME/IP Request ID','并行请求的响应需要关联到原请求，最直接检查哪个字段？','Request ID',[('Ethernet FCS','FCS 不表示应用请求关联。'),('IPv4 TTL','TTL 是 IP 转发跳数相关字段。'),('VLAN DEI','DEI 不标识请求实例。')],'服务端响应保留对应请求的 Request ID，客户端结合连接/服务上下文管理未完成调用。','并行诊断服务代理。','仅按响应到达顺序匹配并行调用。')
single(9,'SOME/IP Field','Field 的 Getter、Setter、Notifier 分别用于什么？','读取、写入、变化通知',[('路由、加密、解密','Field 访问器不是网络安全功能。'),('建链、拆链、重传','这些不是 Field 的语义。'),('供电、休眠、复位','电源服务可能使用 Field，但三者不由 Field 定义。')],'Field 可提供 Getter、Setter 和通知能力；具体接口是否同时提供三者由服务定义决定。','车辆状态服务接口评审。','认为所有 Field 都必须有全部访问器。',1)
single(9,'SOME/IP Fire-and-forget','Fire-and-forget 调用最显著的接口语义是？','不期待正常的应用响应',[('服务一定执行成功','无响应语义不构成成功证明。'),('底层一定使用 UDP','语义不等于固定传输协议。'),('无需定义方法输入参数','是否有参数由接口契约决定。')],'调用方不等待正常的响应消息；要确认业务效果，需要另行定义状态反馈或可靠性机制。','非关键通知型控制接口。','把“不等响应”理解成“无失败可能”。')
single(9,'SD OfferService','SOME/IP-SD OfferService 主要用于什么？','宣告服务实例可用性',[('替代所有事件负载','Offer 不承载所有业务事件值。'),('强制把 TCP 改为 UDP','Offer 不改变传输协议栈定义。'),('认证固件签名','这是安全更新验证职责。')],'Offer 描述服务实例、版本和端点等发现信息；收到 Offer 后仍需检查版本兼容和所需连接条件。','启动期服务发现。','认为收到 Offer 等于每个方法调用已成功。',1,'sd')
single(9,'SD Eventgroup','为什么订阅 SOME/IP 事件时需要 Eventgroup？','SD 以事件组管理订阅关系',[('事件组就是 IP 子网','Eventgroup 为服务接口层对象。'),('所有事件组必须只有一个事件','一组可含多个事件/通知，具体由接口定义。'),('事件组取消版本检查','事件组不能替代接口版本兼容。')],'事件/Field Notifier 归属事件组，客户端订阅目标组。应从服务定义核对组与事件的映射。','定位有 Offer 但无事件。','把事件 ID 直接当作 Eventgroup ID。',2,'sd')
single(9,'SOME/IP Return Code','普通响应中的 Return Code 应如何使用？','与 Message Type 和服务契约一起解释',[('等价于 TCP ACK 序号','这是应用协议字段而非传输确认。'),('永远代表物理网络故障','应用错误也可以通过协议报告。'),('可以忽略消息长度和版本','这些校验独立且不可省略。')],'消息类型表明响应/错误等语义，Return Code 表明相应结果；业务 payload 还可能有额外状态。','跨供应商接口联调。','仅看返回码字节而忽略上下文。')
multi(9,'SOME/IP header validation','接收不可信 SOME/IP 流量，哪些验证合理？（多选）',[('校验 Length 与可用缓冲区',True,'防止越界并处理 TCP 半包。'),('核对协议和接口版本',True,'不兼容版本不能按相同布局盲目解析。'),('按接口定义检查负载约束',True,'固定头有效不代表业务数据有效。'),('因有 TCP 就信任所有长度',False,'TCP 保证传输语义，不保证应用长度合法。')],'先校验封装边界，再验证接口和业务内容；同时给缓冲区设置上限。','服务网关输入校验。','把可靠传输视作可信输入。')
multi(9,'SOME/IP service unavailable','客户端长期收不到目标服务事件，哪些应检查？（多选）',[('订阅对应 Eventgroup 及 ACK',True,'未建立订阅时不能假设服务会推送。'),('SD TTL 与续订',True,'订阅有效期可能到期。'),('组播地址、VLAN、路由策略',True,'控制面成功不保证数据面可达。'),('只查看 CAN 终端电阻',False,'题设为以太网服务问题，CAN 电阻不能解释该数据路径。')],'同时检查控制面订阅状态和事件数据路径，并核对服务版本与端点。','SD 抓包联调。','有 Offer 就忽略订阅与网络策略。',4,'sd')
boolean(9,'SOME/IP instance identity','SOME/IP 固定 16 字节头中含有独立的 Service Instance ID 字段。',False,'固定头含 Service ID 等字段，没有独立 Instance ID 字段；实例由发现/端点和配置上下文区分。','同一服务多实例设计。','从业务头里搜索并不存在的实例字段。')
boolean(9,'SD TTL expiration','SD TTL 过期后，客户端仍可以把旧 Offer 当作永久可用承诺。',False,'TTL 限定可用信息有效期。客户端需处理停止提供、超时和重启，旧信息不能作为永久服务可用保证。','服务恢复状态机。','缓存端点后永不失效。',2,'sd')
calc(9,'SOME/IP total length','固定头无扩展，Length 字段为 0x00000018，整条 SOME/IP 消息有多少字节？',32,'TotalBytes=8+Length=8+24','Length 24 从 Request ID 起计数，前面的 Message ID 与 Length 自身共 8 字节未计入，总长 32 字节。','流式报文分割。','在 Length 上再加 16 导致多等待 8 字节。')
calc(9,'SD TTL timeline','教学模型：t=5 s 收到 TTL=10 s 的 Offer，其后没有续期或停止消息，信息在 t=多少秒到期？',15,'Expiry=ReceiveTime+TTL','有效期按接收时刻加 TTL，本模型为 5+10=15 s；实际计时精度和状态转换应按使用的 SD 规范与实现核对。','测试超时与续约边界。','从 ECU 上电时刻开始算本次 TTL。','sd')
essay(9,'SOME/IP header decode','解析教学头 1234 0001 00000008 0042 0007 01 01 00 00；指出 Service、Method、Client、Session 和 payload 长度。','按网络字节序：Service=0x1234，Method=0x0001，Client=0x0042，Session=0x0007。Length=8，只覆盖剩余固定头，因此 payload 为 0 字节；Message Type 0x00 表示请求。',['四个 ID 正确','Length 与负载关系','请求消息类型'],'SOME/IP 手工解码。','把 8 解释成 8 字节业务 payload。',3,'ethernet',packetData='12 34 00 01 00 00 00 08 00 42 00 07 01 01 00 00')
essay(9,'SD startup phases','为什么服务发现启动使用随机等待、重复发送与稳定期周期宣告，而非所有 ECU 同时高速发包？','分散初始发送可降低同步启动的瞬时拥塞；重复阶段提高快速发现机会，稳定期降低持续开销。实际计时参数由项目配置，不存在适用于全部车型的一组固定等待时间。',['减小启动同步突发','发现速度与负载权衡','配置参数不能泛化'],'整车冷启动发现性能。','把某车型 SD 定时值当成协议唯一值。',3,ref='sd')
essay(9,'Subscription vs method','方法调用成功但事件收不到，为什么不能据此排除服务发现问题？','方法请求/响应和事件订阅是不同交互。方法端点可达不证明 Eventgroup 订阅已被接受；需检查 Subscribe/ACK、TTL、组播端点及事件触发条件。',['两类交互区别','订阅证据','数据面与触发条件'],'感知服务方法正常但状态推送缺失。','把一个成功的 RPC 等同于所有服务能力可用。',3,'troubleshooting',ref='sd')
essay(9,'SOME/IP serialization','接口定义一个 uint16 后跟 uint32，为什么不能直接把 C struct 的 sizeof 字节发送？','C ABI 可能插入 padding、使用主机字节序并因编译选项改变布局。应按接口序列化规则明确字段宽度、顺序和对齐，使用黄金向量跨平台验证。',['padding/ABI','字节序','黄金向量验证'],'Arm ECU 与 PC 工具通信。','把内存布局当成线上协议契约。',3)
essay(9,'Interface version evolution','服务增加一个可选参数，能否只改服务器代码并保持所有旧客户端兼容？','不能直接推断。需评估消息布局、可选字段的编码规则与接口版本契约。用旧客户端/新服务器及反向组合做兼容测试；若不兼容应更新版本或保留旧接口。',['布局影响','版本策略','双向兼容测试'],'跨供应商 API 升级。','把源码里的 optional 自动等同于线兼容。',4,'requirement')
essay(9,'SOME/IP-TP distinction','SOME/IP-TP 与 TCP 分段是否是同一机制？','不是。SOME/IP-TP 是协议级大消息分段/重组机制，常用于 UDP 承载场景；TCP 则提供字节流传输。分别检查 TP 偏移/重组超时与 TCP 序号，不能混用两套状态。',['应用协议与传输层分开','重组状态不同','抓包字段不同'],'大感知对象列表传输。','用 TCP ACK 推断 SOME/IP-TP 重组完成。',3)
essay(9,'Request timeout strategy','一个改变执行器状态的方法超时后，为什么盲目重试可能有副作用？','超时只说明客户端未收到预期响应，不证明服务器未执行。需定义幂等性、事务/请求关联和重试预算，并通过状态查询确认效果；非幂等操作尤其不能无限重发。',['超时非未执行','幂等性','状态确认与预算'],'远程控制接口可靠性。','所有方法都按“读取”一样安全重试。',4,'scenario')
essay(9,'SD reboot handling','服务端重启后 IP 未改变，客户端为何仍需清理部分旧状态？','TCP 会话、订阅、未完成请求与服务可用性都可能失效。依据 SD 重启检测和传输断链事件清理关联状态，重新发现/订阅，避免复用旧会话结果。',['状态失效范围','重启/断链证据','重新建立订阅'],'ADCU 应用单独重启。','IP 不变就认为应用状态未变。',4,ref='sd')
essay(9,'Service safety boundary','一个服务返回“车速有效”，客户端是否可以不做超时检查？','不可以。有效位反映发送时或业务计算时的状态，不证明接收数据仍新鲜。客户端应按接口安全需求检查数据年龄、更新周期和失效反应；具体时间限值由分析确定。',['有效性与新鲜度分开','接收超时','项目安全需求约束'],'跨 ECU 车速服务消费。','用有效位代替数据年龄。',3,'scenario')
essay(9,'Request ID concurrency','两个并发调用共用相同 Request ID，响应顺序又可变，会出现什么问题？','客户端可能无法唯一匹配响应与调用，造成回调错误或超时状态污染。应在未完成调用的相关作用域内管理唯一性，处理回绕、取消及迟到响应。',['关联冲突','作用域内唯一性','迟到/回绕处理'],'并发 RPC 客户端源码审查。','只按 arrival order 匹配响应。',4,'code',codeBlock='send(methodA, requestId=7);\nsend(methodB, requestId=7);\n// callbacks keyed only by requestId',language='cpp')
essay(9,'SOME/IP availability requirement','为“服务恢复后客户端应自动工作”补充可测试的验收内容。','明确恢复事件、版本/实例选择、发现超时、订阅重新建立、缓存失效、首个有效新数据判据和失败退避。测试服务器进程重启、网络分区、重复 Offer 与旧响应迟到。',['可用判据','状态重建与缓存','异常与边界场景'],'服务恢复需求评审。','把收到任意 Offer 当成全部业务恢复。',5,'requirement',ref='sd')

# 10 AUTOSAR — R22-11 architecture and original integration exercises.
single(10,'RTE / Runtime Environment','Classic 应用 SWC 通过什么标准化层与其他 SWC 和基础软件交互？','RTE',[('PHY','PHY 是物理层器件/功能。'),('BootROM','BootROM 不承担常规组件通信接口。'),('PCB','PCB 是硬件载体。')],'RTE 把应用组件接口映射到配置的通信和服务，降低 SWC 对具体 ECU 实现的依赖。','复用应用组件。','把 SWC 直接绑定到寄存器地址。',1)
single(10,'MCAL / Microcontroller Abstraction Layer','更换 MCU 后，哪一层最直接承担寄存器级外设驱动适配？','MCAL',[('UDS Tester','诊断仪不是 MCU 抽象层。'),('SWC 的业务算法','业务算法应尽可能避免硬件适配细节。'),('ARXML 注释','注释本身不实现硬件驱动。')],'MCAL 提供微控制器相关驱动接口。更换 MCU 仍需评估上层时序、资源和配置，不能推断只替换一个库就必然完成移植。','MCU 平台迁移。','把抽象接口理解成完全免测试的硬件替换。',1,'mcal')
single(10,'PduR / PDU Router','AUTOSAR 通信栈中主要负责按配置路由 PDU 的模块是？','PduR',[('DEM','DEM 负责诊断事件管理。'),('NvM','NvM 管理非易失数据块。'),('Port Driver','Port 配置 MCU 引脚属性。')],'PduR 在上下层模块间转送 PDU；它不等于 IP 路由器，也不负责解释全部业务信号。','检查诊断 PDU 路由链。','把 PDU 路由误认为信号缩放或业务逻辑。',1,ref=('AUTOSAR Layered Software Architecture R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_EXP_LayeredSoftwareArchitecture.pdf'))
single(10,'DCM vs DEM','请求 ReadDTCInformation 时，诊断协议处理与事件存储管理分别主要对应什么？','DCM 与 DEM',[('DEM 与 Port','Port 不提供诊断协议处理。'),('CanIf 与 ADC','它们不是诊断应用层及事件管理职责。'),('RTE 与 PLL','PLL 是时钟功能。')],'DCM 处理诊断服务协议和访问流程，DEM 管理事件状态与 DTC 相关数据；DCM 可通过 DEM 接口取得诊断信息。','DTC 服务源码追踪。','因为都有 Diagnostic 就混淆职责。',2,ref=REF[12])
single(10,'CanIf vs CanTp','CAN 诊断多帧分段与重组主要由哪个模块负责？','CanTp',[('CanIf','CanIf 抽象 CAN 驱动接口，不承担 ISO-TP 全部传输状态机。'),('Dio','Dio 访问数字输入输出。'),('Det','Det 报告开发错误。')],'CanTp 实现 CAN 上的传输协议机制；CanIf 提供接口抽象，二者处于不同功能层。','定位连续帧超时。','把 CAN 控制器收发成功当成 TP 重组成功。',2,ref=('AUTOSAR Layered Software Architecture R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_EXP_LayeredSoftwareArchitecture.pdf'))
single(10,'ARXML','ARXML 在 AUTOSAR 工具链中的主要角色是？','描述模型和配置的交换格式',[('通用 ECU 可执行文件','ARXML 不是机器码镜像。'),('CAN 物理波形','ARXML 不是示波器波形。'),('安全认证证书本身','ARXML 文件存在不构成安全认证。')],'ARXML 承载系统、组件与配置等模型信息；配置工具可能据此生成代码，但仍需语义和一致性检查。','跨工具交付接口模型。','认为 XML 可解析就表示配置正确。',1)
single(10,'Adaptive ARA','Adaptive Platform 的 ARA 更接近什么？','应用访问平台功能的标准化接口集合',[('CAN FD 仲裁位','ARA 不是 CAN 字段。'),('MCU 熔丝位','ARA 不代表硬件配置位。'),('仅一种特定芯片的 BootROM','ARA 不是芯片特定启动代码。')],'ARA 面向 Adaptive 应用和功能集群的交互；它与 Classic 的 RTE 架构概念不能简单逐项等同。','ADCU AP 软件架构阅读。','将 Adaptive 当成仅改名的 Classic BSW。',2,'adaptive')
single(10,'CDD / Complex Device Driver','需要满足特殊硬件快速访问且标准驱动路径不适合时，应如何看待 CDD？','可用作特殊实现路径，但仍需明确接口与安全约束',[('CDD 可以忽略并发和内存保护','特殊路径不豁免系统约束。'),('CDD 等价于外部云服务','它是 ECU 软件架构中的驱动概念。'),('所有 SWC 都应绕过 RTE','滥用绕过会损害抽象与集成性。')],'CDD 解决特殊驱动需求，不是取消架构规则的许可；应定义资源所有权、调用上下文和时序。','高带宽传感器驱动集成。','使用 CDD 名称掩盖无约束的跨层访问。',3)
multi(10,'NvM asynchronous workflow','使用异步 NvM 写入，哪些做法合理？（多选）',[('检查请求是否被接受',True,'接口接受与最终写成功是两个阶段。'),('等待/处理完成结果',True,'非易失介质操作可能失败或尚未结束。'),('保证数据缓冲区生命周期',True,'异步访问不能引用已经失效的局部缓冲区。'),('函数返回后立即切断电源',False,'请求接受不表示持久化完成。')],'必须围绕异步作业生命周期设计数据和关机握手，不能只检查 API 的即时返回值。','关机配置保存。','把入队成功当作写入完成。',3,ref=('AUTOSAR Layered Software Architecture R22-11','https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_EXP_LayeredSoftwareArchitecture.pdf'))
multi(10,'AUTOSAR configuration integration','集成来自不同供应商的 BSW 和 MCAL，哪些应核对？（多选）',[('规范版本与接口兼容',True,'不同 release 的接口和配置可能不同。'),('中断、时钟与资源映射',True,'这些决定运行时行为。'),('生成代码与配置基线一致',True,'旧生成物可能与新模型不匹配。'),('只要都叫 AUTOSAR 就无需集成测试',False,'标准化并不消除具体实现和配置差异。')],'版本、资源和生成物必须可追踪，再用实际通信与故障场景验证集成。','量产软件基线集成。','把标准名称当成二进制兼容承诺。')
boolean(10,'Runnable scheduling','Classic Runnable 是被调度执行的实体，因此每个 Runnable 必然有一个独立 OS 线程。',False,'Runnable 可映射到不同任务/事件配置，多个 Runnable 可由同一任务驱动；不能从组件数推断线程数。','任务映射审查。','把模型执行实体与 OS 线程一一等同。')
boolean(10,'Generated code review','配置生成成功就足以证明 AUTOSAR 通信链路满足项目要求。',False,'生成成功只说明工具完成生成，不证明 PDU 路由、网络参数、时序和故障策略满足需求；仍需静态检查和集成验证。','配置工具验收。','以工具无报错替代系统测试。')
calc(10,'Runnable utilization','教学模型：单核周期任务每 10 ms 执行一次，含 3 个 Runnable，其 WCET 为 1、2、0.5 ms。忽略所有额外开销，其 CPU 利用率百分数是多少？',35,'U=(1+2+0.5)/10*100%','执行量 3.5 ms 除以周期 10 ms 得 0.35，即 35%。真实可调度性还需考虑中断、阻塞、优先级与抖动。','周期任务预算。','将利用率小于 100% 当成充分的实时性证明。')
calc(10,'NvM shutdown budget','教学模型：5 个串行 NvM 写作业，每个最坏 4 ms，最后还有 3 ms 完成处理，无重试。至少需预留多少 ms？',23,'T=5*4+3','串行写入总计 20 ms，加完成处理 3 ms 为 23 ms；真实项目还需考虑排队、擦除、重试和供电保持裕量。','关机保持时间估算。','遗漏作业完成后的处理阶段。')
essay(10,'CanIf routing trace','收到 CAN 帧但 DCM 未见请求，如何沿 Classic 栈定位？','按项目配置核对 CAN 控制器过滤、CanDrv/CanIf 的 Rx PDU 映射、CanTp 地址和 PCI、PduR 目标及 DCM 接收缓冲。逐层记录是否回调和长度，避免只在应用层延长超时。',['逐层路径','PDU/地址配置','回调及长度证据'],'诊断接收集成故障。','总线有帧便断言诊断服务已收到。',4,'troubleshooting')
essay(10,'BswM vs EcuM','BswM 与 EcuM 都涉及状态，为什么不能直接删去其中一个当作重复模块？','EcuM 管理 ECU 生命周期相关功能；BswM 依据模式输入进行仲裁并执行配置动作。实际边界和灵活性依 release/配置而定，应以模块契约和状态交互分析区分职责。',['生命周期与模式仲裁','配置/版本边界','交互而非同名替代'],'关机流程架构评审。','看到两个 state machine 就认为功能重复。',3)
essay(10,'ComM communication request','应用不再需要通信却未释放 ComM 请求，可能如何影响休眠？','持续通信请求可能使通道维持通信，进而阻止网络/ECU 进入预期休眠路径。跟踪请求用户、模式变化和 NM 状态，修复请求/释放配对，并验证其他合法唤醒源。',['请求保持影响','追踪请求所有者','配对及回归测试'],'暗电流超标排查。','只关闭 CAN 发送而不处理通信管理状态。',4,'scenario')
essay(10,'WdgM supervision','为什么把硬件 watchdog 周期性喂狗放进高优先级任务，不能自动证明所有软件路径健康？','喂狗任务可能仍运行，而其他任务已死锁或执行流错误。WdgM 的 alive、deadline、logical 等监督思路针对不同失效；应依据安全需求选择监督点、独立性与故障反应。',['喂狗不覆盖全系统','不同监督维度','需求驱动反应'],'ADCU 安全监控设计。','把复位器件存在当作诊断覆盖率充分。',4)
essay(10,'DEM debounce boundary','传感器一次异常采样后没有立刻生成 confirmed DTC，是否一定是 DEM bug？','不一定。事件上报、去抖、失败确认和操作循环规则可能要求不同条件。核对事件配置、输入状态、去抖进度与 DTC status 轨迹，再判定是否偏离需求。',['区分原始异常与确认','配置和操作循环','状态轨迹证据'],'诊断事件集成。','把一次 failed sample 直接等同于 confirmed DTC。',3,ref=REF[12])
essay(10,'ARXML baseline mismatch','新 ARXML 已提交，但构建仍链接旧的生成文件，会造成什么问题？','模型与二进制接口不一致，可能出现信号布局、PDU 长度或调度配置偏差。应锁定工具版本、输入哈希和生成产物基线，CI 验证一致性并避免人工混搭。',['模型/产物不一致','可复现生成证据','CI基线约束'],'供应商交付合并。','只追踪手写源码而忽略生成配置。',4,'scenario')
essay(10,'SchM exclusive area','进入 SchM exclusive area 后能否执行无限等待的外设轮询？','通常不应这样设计。长时间占用排他区可能增加中断/任务阻塞并破坏实时预算；具体实现可能屏蔽中断或使用锁。应保持临界区短且有界，把等待移到可调度上下文。',['实现相关锁语义','阻塞/实时风险','有界临界区'],'驱动并发源码评审。','认为进入排他区后耗时可以不受限制。',4,'code',codeBlock='SchM_Enter_Driver_EXCLUSIVE();\nwhile (!device_ready()) { }\nSchM_Exit_Driver_EXCLUSIVE();',language='c')
essay(10,'Classic and Adaptive coexistence','同一 ADCU 内 Classic 安全 MCU 与 Adaptive AP 共存，接口评审应覆盖哪些内容？','明确启动/关机握手、通信接口和数据新鲜度、时间同步、故障隔离、软件版本兼容及监控反应。平台标准化不能替代跨处理器系统接口需求。',['生命周期接口','数据与时钟','故障和版本边界'],'FSI/AP 联调；具体 FSI 职责取决芯片。','根据平台名称自动推断安全责任分配。',5,'requirement',ref='adaptive')
essay(10,'Adaptive Execution Management','应用进程运行不代表业务服务可用，Execution Management 与服务可用性应如何区分？','进程生命周期状态与业务初始化/通信可用状态不是同一事件。应让应用报告所需执行状态，并依据服务提供与健康条件发布可用性；异常退出要关联重启和依赖策略。',['进程与业务状态区别','可用条件','异常生命周期'],'AP 启动依赖管理。','进程存在就立即发布全部服务可用。',3,ref='adaptive')
essay(10,'AUTOSAR timing requirement','“COM 收到信号应立即通知应用”有哪些需澄清的时序与配置问题？','明确接收事件、COM 处理方式、更新位/超时策略、RTE 数据访问及任务激活方式、端到端截止时间。测试最坏相位、总线负载和任务阻塞，不用“立即”代替可测上限。',['起点终点','处理/激活配置','最坏情况验证'],'信号链需求评审。','只测平均时延而不定义截止时间。',4,'requirement')
essay(10,'Det vs production fault','Det 开发错误报告和量产诊断故障管理为什么要区分？','开发错误用于发现 API 使用或配置等开发问题；量产故障需定义去抖、存储、恢复和诊断读取。不能假设 Det 日志天然构成可售后读取的 DTC，也不能任意把运行故障仅写成开发日志。',['开发与运行故障区别','持久化/去抖','诊断可读性'],'故障报告设计。','所有错误只调用一次 Det 就算处理完成。',2)

# 11 Network Management — protocol behavior vs ECU power policy.
single(11,'Network Request','AUTOSAR NM 的 Network Request 表达什么？','本地用户需要维持网络通信',[('已断开电源','请求网络不等于关闭 ECU。'),('已成功清除 DTC','它不是诊断清码服务。'),('总线必然故障','通信需求本身不说明故障。')],'网络请求是状态机输入，实际通道行为还受 NM/ComM 配置和其他状态影响。','通信需求生命周期管理。','把 request 当成总线物理状态。',1)
single(11,'Network Release','本地用户释放网络后，为什么不能立刻强制关闭收发器？','还需遵循 NM 协调与 ECU 关机条件',[('释放命令会加密总线','NM release 不承担加密。'),('所有其他 ECU 必然已休眠','本地释放不证明其他节点状态。'),('CAN 控制器会自动完成全部数据保存','数据保存是软件和电源协同职责。')],'本地请求释放只是前提之一，状态机还要处理其他节点、定时器和应用保留条件。','整车网络休眠。','将本地无需求等同于整网可断电。',2)
single(11,'Repeat Message State','CAN NM 的 Repeat Message State 的主要作用更接近什么？','支持网络启动或重新同步时的 NM 报文交互',[('执行固件擦除','刷写不是该 NM 状态职责。'),('修改 CAN 仲裁规则','仲裁规则由 CAN 协议定义。'),('保证 AP 所有文件已落盘','NM 不验证 AP 文件系统。')],'该状态用于 NM 网络模式内的节点协调。进入和退出条件应按使用 release 与配置分析，不把状态名映射成固定电源电压。','冷启动 NM trace 阅读。','把网络状态直接当成电源 rail 状态。',1)
single(11,'Ready Sleep State','Ready Sleep 的合理理解是？','本地不再请求网络，但仍参与等待网络协调条件',[('ECU CPU 已完全断电','NM 软件状态不证明硬件已断电。'),('所有应用数据已保存','需独立保存完成证据。'),('CAN 终端电阻已移除','NM 不要求移除总线终端。')],'Ready Sleep 属于网络模式中的休眠准备语义，与真正 Bus-Sleep 及 ECU 电源状态不可混为一谈。','区分网络与电源状态。','日志出现 sleep 字样就认定暗电流应立即达标。')
single(11,'NM timeout','NM timeout 持续被有效接收的 NM 报文刷新，可能有什么结果？','网络难以满足进入休眠的时序条件',[('必然清空诊断内存','超时刷新与 DTC 清空无直接关系。'),('自动提高 CAN FD 数据速率','NM 不自动改位速率。'),('所有硬件 wakeup 引脚变低','NM 报文不规定所有 GPIO 电平。')],'持续报文可能维持网络活动；应追溯发送节点、请求来源与实际状态，不仅删除接收超时。','网络不休眠故障定位。','延长/缩短超时而不找持续活动的来源。',3)
single(11,'PNC / Partial Network Cluster','PNC 主要表达什么？','按功能需要划分的部分网络通信集合',[('物理终端电阻值','PNC 是逻辑网络需求概念。'),('每个 CAN 帧的 CRC','CRC 是数据完整性字段。'),('芯片温度传感器','PNC 不表示温度器件。')],'部分网络使不需要的网络部分有机会保持休眠，实际实现涉及系统映射、NM 信息与硬件支持。','降低无关 ECU 唤醒。','把 PNC 简化成单个 ECU 的 IP 地址。',1)
single(11,'Selective wakeup','选择性唤醒的关键目标是？','只对满足配置条件的总线活动触发唤醒',[('任何毛刺都唤醒全车','这与减少非必要唤醒的目标相反。'),('替代所有安全认证','唤醒过滤不等价于身份认证。'),('保证零静态电流','监听唤醒仍有功耗。')],'选择性唤醒需要收发器能力与过滤配置配合；协议层部分网络信息与硬件唤醒功能应分别验证。','低功耗网络设计。','把过滤唤醒视作零功耗或安全防护。',2)
single(11,'NM vs power FSM','日志显示 Bus-Sleep 后 AP 仍运行，首先应如何判断？','检查网络状态与项目电源状态机的映射',[('立即认定 CAN 标准被违反','NM 状态不规定 AP 必须瞬时掉电。'),('删除 AP 关机握手','会破坏数据和系统依赖。'),('更换所有终端电阻','无证据支持该硬件动作。')],'Bus-Sleep 是网络管理状态。AP 可能合法执行 after-run、保存或其他任务，是否异常由项目需求决定。','FSI/AP 下电协调。','用网络状态名推断全部电源行为。',3)
multi(11,'No-sleep evidence','整车网络不能休眠，哪些证据应一起采集？（多选）',[('各节点 NM Tx/Rx 时间线',True,'有助找出持续刷新网络的节点。'),('ComM 用户请求/释放记录',True,'能定位本地未释放需求。'),('硬件唤醒源及电源状态',True,'可区分网络请求与硬件反复唤醒。'),('只保留最后一条 Bus-Sleep 日志',False,'单个末态无法还原持续活动来源。')],'用同步时间线关联请求来源、NM 状态和硬件唤醒，先定位维持条件。','暗电流异常专项。','只有总线抓包却不看内部请求者。',4)
multi(11,'PN integration','部分网络集成应检查哪些项？（多选）',[('功能到 PNC 的映射',True,'错误映射会唤醒过多或不足。'),('NM PDU 中 PN 信息布局',True,'收发双方须一致解析。'),('收发器唤醒过滤能力与配置',True,'硬件能力决定低功耗接收行为。'),('把所有通道硬编码为永远请求',False,'该做法绕过节能需求而非解决集成。')],'逻辑功能、协议配置和硬件唤醒需端到端一致。','跨供应商部分网络验证。','只验证单 ECU 配置文件语法。')
boolean(11,'NM User Data','NM User Data 中每个字节的业务意义都可不经项目接口定义直接套用到所有车型。',False,'NM 数据布局与配置受规范选项和项目定义影响。须核对所用 release、功能使能和通信矩阵，不能擅自解释为通用业务信号。','跨项目 trace 复用。','将旧项目字节含义照搬到新平台。')
boolean(11,'Local silence','本 ECU 不发送应用 CAN 报文，就必然已经进入 Bus-Sleep。',False,'应用报文、NM 报文、控制器和收发器状态不是同一证据。需结合 NM 状态、定时器和网络活动判断。','休眠判据评审。','用应用 Tx 静默替代网络状态观测。')
calc(11,'NM timing teaching model','教学状态机：最后一次 NM 在 t=100 ms，超时 500 ms 后进入准备阶段，再等待 200 ms，无其他活动。最早 t=多少 ms 可转入 Bus-Sleep？',800,'T=100+500+200','按题设串行条件为 800 ms；真实 NM 有其他状态转换与配置条件，不能把题设数字当成 AUTOSAR 默认强制值。','定时器边界练习。','把两个串行等待当成并行最大值。')
calc(11,'NM PDU traffic model','教学模型：8 个节点各每 100 ms 发一个 8 字节 NM PDU，仅计算 payload，整网每秒 NM payload 字节数是多少？',640,'BytesPerSecond=8*(1000/100)*8','每节点 10 帧/s，共 80 帧/s，每帧负载 8 字节，合计 640 B/s；不含 CAN 帧开销、填充、重传和其他业务。','估算 NM 开销。','把 payload 字节率当成完整总线负载。')
essay(11,'Repeat message request','一节点唤醒后其他节点未如预期保持网络，如何检查 Repeat Message 相关交互？','对齐唤醒时刻、NM 状态和报文控制位，核对 Repeat Message 请求与定时配置、接收使能及 ComM 需求。比较各节点所用 release/选项，按状态图定位首先缺失的事件。',['时间对齐','状态与控制位','版本和配置一致'],'网络启动协同。','只看某一帧存在而忽略收发时序。',4,'troubleshooting')
essay(11,'Prepare Bus-Sleep wake','教学模型已进入 Prepare Bus-Sleep，此时收到合法唤醒需求，应如何设计电源协同？','按照选定 NM 规范和 ECU 电源策略返回相应活动路径，取消未完成关机或安全重启资源。必须定义资源已部分关闭时的回退、请求锁存和竞态处理。',['网络与电源交互','部分关机回退','竞态/锁存'],'关机瞬间再次开门。','仍按原定时无条件切断全部电源。',4,'scenario')
essay(11,'Timer reset bug','代码每个周期都把 nmTimeout 设为初值，即使没有接收报文，可能出现什么现象？','超时计时永远无法到期，网络可能一直停留在活动路径。应只在规范定义的重启事件发生时重置，并测试无报文、边界接收与计时回绕。',['指出永不超时','事件驱动重置','边界测试'],'NM 定时器代码审查。','把周期性 main function 调用当成网络活动。',4,'code',codeBlock='void Nm_Main(void) {\n  nmTimeout = timeoutInitial;\n  if (nmTimeout == 0) enterPrepareSleep();\n}',language='c')
essay(11,'Wakeup loop root cause','每次 Bus-Sleep 后 50 ms 再次唤醒，周期重复，应怎样建立故障树？','区分本地引脚、收发器总线唤醒、软件请求和供电复位。同步测唤醒脚/电源与 NM trace，检查误配置发送者、GPIO 毛刺和重启后默认请求，逐项隔离验证。',['四类唤醒来源','软硬件同步证据','隔离验证'],'数值为教学观测，不是通用定时。','先固定认为是某一个 ECU 的 NM bug。',4,'troubleshooting')
essay(11,'Diagnostic keep awake','诊断会话为何可能与休眠发生冲突？','TesterPresent、刷写或诊断活动可能通过项目通信/电源保留策略维持网络；要区分 UDS 会话、ComM 请求和电源禁止休眠的关联。定义结束/超时释放路径，避免诊断断开后永久保留。',['层次区分','结束与超时释放','异常断开测试'],'维修诊断与功耗联调。','把 Programming Session 当成协议自动保证的永久供电。',3,'scenario')
essay(11,'Node-specific fault isolation','移除节点 A 后网络能睡，可以直接判定 A 的收发器损坏吗？','不能。A 可能有合法未释放的软件请求、错误周期 NM、配置差异，或被其他节点刺激。保留 A 内部状态并对照断开总线/停止应用/替换硬件，定位软硬件因果。',['现象不等于器件根因','内部需求证据','对照实验'],'工程故障闭环。','用拔除节点结果替代根因证据。',4,'troubleshooting')
essay(11,'PNC dependency graph','功能 F 依赖两个 ECU，若 PNC 只包含发送方，会有什么风险？','接收或执行方可能仍休眠，导致功能请求无消费者。应从功能链建立依赖图，将通信/执行节点与必要网关纳入映射，并测试只唤醒最小集合时的端到端功能。',['依赖链','网关与接收者','最小集合验证'],'部分网络配置评审。','只按报文发送节点划分功能网络。',3,'requirement')
essay(11,'NM release ownership','两个模块都能请求网络，计数/所有权管理不当可能怎样导致误休眠？','若模块 B 的释放清除了模块 A 的有效请求，网络可能提前休眠。应为每个合法用户管理独立请求状态，定义重复请求/释放语义并测试交错顺序。',['请求所有权','聚合规则','交错顺序测试'],'多业务通信需求仲裁。','用一个全局 bool 随意覆盖所有用户。',4,'code',codeBlock='void releaseAnyUser(void) { networkRequested = false; }',language='c')
essay(11,'UDPNM vs CAN NM','为什么不能把 CAN NM 定时与报文配置文件直接复制为 UDP NM？','两种承载的下层接口、报文传递、组播和配置模型不同。可复用网络协调需求，但要按各自模块规范映射参数并重新验证丢包、链路恢复和启动时序。',['承载和接口差异','需求复用而非文件照搬','异常重新验证'],'以太网网络管理迁移。','把名称都有 NM 当作二进制相同。',3)
essay(11,'Sleep acceptance criteria','编写网络休眠验收条件时，应至少区分哪三类观测？','区分网络通信静默/NM 状态、ECU 电源状态与稳态电流。定义起点、允许的 after-run、活动例外和测量窗口，并保证日志采集本身不阻止休眠。',['三类观测分离','计时窗口与例外','测量扰动'],'低功耗验收。','只写“总线无报文”就认定功耗达标。',4,'requirement')
essay(11,'NM measurement disturbance','为什么连接调试器后休眠问题消失或电流变高，都不能直接代表量产行为？','调试器可改变时序、时钟/复位和低功耗进入条件。采用不阻塞的事件记录与独立电流/总线观测，对比有无调试器并记录构建配置，才能排除观察扰动。',['调试器影响','非侵入观测','构建与对照'],'间歇休眠故障。','忽略调试模式对硬件和软件的影响。',3,'troubleshooting')

# 12 UDS — standard service semantics, project-specific access conditions.
single(12,'UDS / Unified Diagnostic Services','UDS SID 0x22 的服务名称是什么？','ReadDataByIdentifier',[('WriteDataByIdentifier','写 DID 对应 0x2E。'),('DiagnosticSessionControl','会话控制对应 0x10。'),('RequestDownload','下载请求对应 0x34。')],'0x22 按 DID 读取数据。DID 的实际业务含义、长度和访问条件需从项目诊断定义获取。','诊断 DID 读取。','仅凭 DID 数值猜测所有 OEM 的业务。',1)
single(12,'UDS positive SID','请求 SID=0x10，正常肯定响应 SID 是多少？','0x50',[('0x10','肯定响应 SID 与请求 SID 不相同。'),('0x7F','0x7F 表示否定响应格式。'),('0x90','不是请求 SID 加 0x40 的结果。')],'该服务肯定响应 SID 为请求 SID 加 0x40，即 0x50；响应中的会话及时间参数还需解析。','诊断 trace 初识。','只看首字节就忽略完整响应长度。',1)
single(12,'UDS negative response','报文 7F 22 31 中，0x22 和 0x31 分别是？','原请求 SID 与 NRC',[('两个 DID','否定响应格式不是两个 DID。'),('CAN ID 与 DLC','它们是 UDS payload 字节。'),('IP 端口与 TCP 标志','不属于 TCP 头。')],'否定响应的 0x7F 后回显请求 SID，再给出 NRC。0x31 常对应 RequestOutOfRange，具体触发条件须结合服务配置。','失败 DID 读取分析。','把 NRC 误作肯定响应中的业务数据。',2)
single(12,'UDS NRC 0x78','收到 7F 31 78，最准确含义是？','请求已接收，但处理尚未完成',[('Routine 已保证成功','pending 不是最终结果。'),('TCP 连接必须立即断开','UDS pending 本身不要求断 TCP。'),('所有超时可以永久关闭','仍须遵循 P2* 和项目的处理策略。')],'0x78 为 ResponsePending，测试端按扩展响应计时等待后续结果；仍需有有界等待和异常策略。','长耗时例程处理。','把 pending 当最终失败或无限期成功承诺。')
single(12,'UDS P2 vs S3','S3Server 定时主要关联什么？','非默认诊断会话的活动超时管理',[('CAN 位采样点','那是 CAN 位时序。'),('固件分区大小','不属于诊断会话定时。'),('TCP 接收窗口','那是传输层流量控制。')],'P2/P2* 处理响应时间语义，S3 关联会话活动维持；实际配置和触发条件按使用规范与实现核对。','诊断仪维持会话。','把所有诊断超时统一命名 P2。')
single(12,'UDS SecurityAccess','UDS 0x27 SecurityAccess 最主要控制什么？','受限制服务/数据的访问权限',[('网络一定已加密','访问解锁不等同于整条链路加密。'),('固件写入必然成功','写入与镜像验证还有独立阶段。'),('CAN bus-off 恢复','这是其他层级机制。')],'SecurityAccess 解锁相应安全级别，具体算法、尝试限制与权限由规范/项目设计；不得在工具中硬编码泄露密钥。','维修与编程权限。','把解锁、认证、传输加密和签名验证混为一谈。',1)
single(12,'UDS 0x3E','TesterPresent 的主要用途是什么？','维持诊断会话活动',[('测量芯片结温','温度值可通过 DID 等读取，非该服务固有功能。'),('擦除全部 Flash','擦除一般通过项目定义例程等流程。'),('修改 VLAN','不是 TesterPresent 标准语义。')],'TesterPresent 表示诊断仪仍在参与会话；它不自动满足所有电源保留、安全解锁或刷写前提。','长诊断流程会话保持。','认为发送 TesterPresent 即可禁止所有电源策略。',1)
single(12,'UDS physical addressing','需要仅目标 ECU 回复某个诊断请求，通常应采用哪种寻址语义？','Physical addressing',[('Functional addressing','功能寻址面向一类/多个接收方，不是指定单服务器语义。'),('Ethernet broadcast 永远等同物理寻址','链路广播与诊断地址语义不相同。'),('随机选择 DID','DID 不是诊断服务器寻址。')],'物理寻址表达一对一目标。CAN ID 或 DoIP 逻辑地址映射需由项目配置提供，不能推断通用固定地址。','避免多 ECU 同时响应。','把广播 MAC 与功能诊断完全等同。')
multi(12,'DID access conditions','0x22 读取某 DID 遭拒，哪些条件可能需要核对？（多选）',[('诊断会话',True,'DID 可仅在指定会话可读。'),('安全级别/认证状态',True,'权限可能限制访问。'),('项目配置的运行条件',True,'例如特定电源或功能状态，必须有明确规格。'),('认为所有 DID 永远公开可读',False,'服务存在不等于所有 DID 均可访问。')],'区分“不支持 DID”与访问条件不满足；用诊断描述和实际状态验证。','DID 访问矩阵联调。','只根据网上 NRC 列表猜根因。')
multi(12,'UDS trace evidence','定位诊断响应超时，哪些时间点有价值？（多选）',[('请求最后一字节交付应用/协议边界',True,'计时起点须与所用层和规范一致。'),('首个响应及 ResponsePending',True,'有助区分处理和传输等待。'),('底层分段/流控及重传轨迹',True,'传输问题可影响端到端时延。'),('只记录界面弹出超时的时刻',False,'单一末端时刻无法定位延迟分布。')],'先定义测量边界，再把 UDS 和下层传输时间线对齐，避免混用 P2 与 TP 超时。','CAN/DoIP 诊断性能。','用 UI 卡顿时间代替协议计时。',4)
boolean(12,'DID semantics','某项目 DID 0xF1XX 代表电压，说明所有 OEM 都必须用该 DID 读取相同电压。',False,'部分 DID 可能有标准化定义，但不能从任意项目示例推导通用含义。需要核对明确标准定义和 OEM 诊断描述。','跨项目诊断脚本迁移。','把示例 DID 业务当成行业强制要求。')
boolean(12,'Suppress Positive Response','设置 Suppress Positive Response 位就表示请求不再可能有任何否定响应。',False,'该位针对肯定响应的抑制语义，不等于屏蔽所有错误响应。否定响应规则还受服务和寻址方式影响，应按规范处理。','诊断客户端响应预期。','把无肯定响应误判为服务未执行。')
calc(12,'UDS negative payload size','不含 CAN/ISO-TP/DoIP 头，普通 UDS 否定响应 7F 2E 33 含多少字节？',3,'1 byte negative SID+1 echoed SID+1 NRC','三个字节分别为 0x7F、请求服务 0x2E 与 NRC 0x33。传输层额外头或 padding 不计入本题。','区分协议层长度。','把 CAN DLC 或固定 padding 当成 UDS 长度。')
calc(12,'UDS response SID calculation','ReadDTCInformation 请求 SID 0x19，其肯定响应 SID 换算为十进制是多少？',89,'0x19+0x40=0x59=89','请求 0x19 加 0x40 得 0x59，即十进制 89。服务子功能和 DTC 数据仍需按实际格式解析。','十六进制诊断报文练习。','把 0x59 当成十进制 59。')
essay(12,'Diagnostic session matrix','为什么服务“支持 0x31”仍不足以说明任何例程可以随时启动？','0x31 是服务入口，具体 RID、子功能、会话、安全权限、运行前提及状态转换由诊断定义约束。应查服务/会话矩阵和例程接口，再验证启动、停止和结果查询的允许顺序。',['SID/RID 区别','权限与前提','子功能和顺序'],'例程控制集成。','把服务存在当成所有例程无条件可用。',3)
essay(12,'NRC interpretation','收到 NRC 0x22 ConditionsNotCorrect，应该怎样获取可行动的排查信息？','读取项目规定的前提条件及实际电源、车速、温度、故障等状态；用 DCM/应用拒绝路径日志定位具体未满足项。NRC 是类别，不能凭一个字节断言具体传感器故障。',['核对前提规格','状态及拒绝日志','NRC不能唯一定位'],'编程前提拒绝。','把 NRC 0x22 固定解释成蓄电池电压低。',4,'troubleshooting')
essay(12,'DTC clear vs repair','ClearDiagnosticInformation 成功是否代表原始物理故障已经修复？','不代表。清除诊断记录不改变故障物理原因；满足监测条件后故障可再次检出。维修应验证监测运行、故障不再出现和相关功能恢复，不能以一次清码成功结案。',['记录与根因区分','监测重运行','功能验证'],'售后故障闭环。','清码后暂时无灯就证明故障消失。',2)
essay(12,'ECUReset response timing','请求 ECUReset 后连接断开，如何区分预期复位与异常崩溃？','依据项目定义的响应与复位顺序，检查肯定响应、复位原因、启动日志和恢复时间。连接断开本身不足定性；需验证请求被接受及重启后身份/版本/诊断可用性。',['项目顺序','复位原因证据','恢复验证'],'远程复位测试。','只凭 TCP 断链就判服务失败。',3,'scenario')
essay(12,'Diagnostic concurrency','两个诊断客户端同时修改会话和安全级别，服务器设计需考虑什么？','明确连接、协议、诊断地址与会话资源的作用域及仲裁规则，定义并发请求处理、资源占用和权限失效。测试客户端断开、超时和抢占，不假定每个 TCP 连接都有完全隔离的 ECU 状态。',['状态作用域','并发仲裁','断开/抢占验证'],'DoIP 多客户端。','把传输连接隔离当成所有 ECU 业务状态隔离。',5,'requirement')
essay(12,'UDS trace review','教学轨迹：10 03 → 50 03 ...，22 12 34 → 7F 22 33。可确认什么，不能确认什么？','可确认会话切换得到肯定响应、DID 读取被安全访问类别 NRC 拒绝。不能由此确认 DID 数据格式、解锁算法或所有其他前提均满足；需查 DID 访问矩阵与安全状态。',['两条响应语义','NRC局限','后续查证依据'],'数值 DID 0x1234 仅为教学假设。','自动推断该 DID 不存在。',3,'can',traceData='Tx: 10 03\nRx: 50 03 ...\nTx: 22 12 34\nRx: 7F 22 33')
essay(12,'UDS Authentication vs SecurityAccess','0x29 Authentication 与传统 0x27 SecurityAccess 为什么不能直接认为互为同义替代？','两者有不同协议流程和安全模型，认证可涉及证书/角色等机制，具体 profile 与支持项必须核对。客户端应按服务、版本与权限映射设计，不把所有 0x27 的 seed/key 脚本套到 0x29。',['流程/模型不同','profile和版本','权限映射'],'诊断安全升级。','仅替换 SID 就期待旧脚本工作。',4)
essay(12,'ReadMemoryByAddress boundary','为什么允许读取某 DID 不能自动推出允许 0x23 读取任意内存地址？','DID 是受控数据接口，内存读涉及地址范围、大小、会话与安全权限，可能泄露代码/密钥或触及不安全区域。必须独立定义白名单和边界检查。',['接口与原始地址区别','独立权限','范围及长度检查'],'诊断访问安全评审。','把同属读取服务当成相同权限。',3,'requirement')
essay(12,'InputOutputControl recovery','使用 0x2F 控制风扇测试后，为什么必须设计 returnControlToECU 与异常退出恢复？','诊断控制临时覆盖正常控制时，退出/断线/超时后必须按项目安全策略恢复所有权，避免风扇停在测试值。定义会话变化、复位和安全故障优先级，并验证释放路径。',['控制权临时覆盖','正常/异常释放','安全优先级'],'执行器诊断测试。','只测试设定值生效而不测试控制权恢复。',4,'scenario')
essay(12,'ResponsePending abuse','服务器每隔很短时间永久发送 0x78，客户端是否应永远等待？','不应。客户端须按规范计时规则和项目有界操作预算处理；永久 pending 可能掩盖任务卡死。记录 pending 次数、操作状态与最终超时反应，并确认取消/恢复不会破坏 ECU 状态。',['有界等待','任务状态证据','恢复策略'],'擦除或依赖检查卡死。','把每次 0x78 当成可无限延长的成功凭证。',4,'troubleshooting')
essay(12,'DID requirement review','需求“读取温度 DID 返回当前温度”还缺什么？','定义 DID、编码/字节序、单位/缩放、量程、不可用值、采样年龄、访问会话/权限、错误响应和更新时间。温度源与故障替代值也要明确，便于端到端验证。',['数据编码','时效与无效值','访问和错误条件'],'温度诊断接口规范。','只定义 DID 号而省略量纲与数据有效性。',4,'requirement')

# 13 DoCAN / ISO-TP / DoIP — explicit Classical CAN teaching cases.
single(13,'ISO-TP / Transport Protocol','Classical CAN 正常寻址，8 字节数据场、普通 1 字节 SF PCI 时，Single Frame 最多携带多少应用字节？','7',[('8','需要为单帧 PCI 留 1 字节。'),('6','6 是常见 First Frame 中剩余的负载量，不是本题 SF。'),('64','这是 CAN FD 最大数据场量级，不适用于题设。')],'本题限定 Classical CAN 普通正常寻址 SF：8-1=7 字节。CAN FD 与扩展寻址等格式不能沿用该数字。','UDS 单帧长度判断。','脱离寻址与 CAN 类型直接记忆“最大 7”。',2)
single(13,'ISO-TP First Frame','First Frame 的核心作用是什么？','声明多帧消息长度并开始传送数据',[('确认全部应用服务成功','FF 只是传输阶段。'),('设置 ECU 安全等级','安全权限属于诊断应用。'),('取代所有 Consecutive Frame','后续数据仍需 CF。')],'FF 建立多帧接收上下文，接收方通过 FC 调节后续发送，应用通常等待完整消息重组。','诊断大响应分析。','把收到 FF 当成应用数据已经完整。',1)
single(13,'ISO-TP Flow Control','多帧传输中，Flow Control 通常由谁发给谁？','接收方发给发送方',[('发送方发给自己','流控反映接收方处理能力。'),('所有总线节点广播确认','不是 CAN ACK 的替代广播。'),('仅由 UDS 应用直接替代 PCI','FC 是传输层报文。')],'接收方用 FC 表达发送状态、Block Size 和 STmin 等信息，发送方遵守相应传输约束。','FF 后无 CF 定位。','把 FC 与 CAN ACK 或 UDS response 混淆。',1)
single(13,'ISO-TP Block Size','BS=4 的 CTS 后，发送方发送 4 个 CF 且消息仍未完成，通常应做什么？','等待下一次 Flow Control',[('无限继续发送','BS 是本次允许发送的 CF 块限制。'),('立即断电','与流控语义无关。'),('把 CF 当成新 UDS 请求','它们仍属于原多帧消息。')],'按块发送为接收端提供继续控制机会，剩余数据需在后续 FC 允许后传输。','接收缓冲与流控测试。','把 BS 当作整条消息最多帧数。')
single(13,'ISO-TP STmin','STmin 最直接约束什么？','连续帧发送间隔的最小值',[('UDS 会话有效期','那是不同层级定时。'),('CAN 采样点','采样点是位时序配置。'),('以太网 MTU','与 CAN TP 帧间隔不同。')],'STmin 是接收方流控参数，不能当成最大允许端到端响应时间。具体编码包括毫秒及特定微秒范围。','刷写吞吐调优。','降低 STmin 后忽略接收处理能力。')
single(13,'ISO-TP CF sequence','普通 ISO-TP Consecutive Frame 的序列号占多少位？','4',[('8','CF PCI 的低半字节为序列号。'),('16','不是 16 位计数。'),('32','不是 32 位计数。')],'CF PCI 高半字节标识帧类型，低 4 位是序列号并按模 16 回绕。需结合上下文验证顺序。','CF 丢失/乱序检查。','把完整 PCI 字节当作线性不回绕计数。',1)
single(13,'DoIP generic header','DoIP 通用头长多少字节？','8',[('16','16 是 SOME/IP 常见固定头大小。'),('4','仅版本与类型还不足完整 DoIP 头。'),('64','不是 CAN FD 数据场大小。')],'DoIP 通用头由版本、反版本、Payload Type 和 Payload Length 构成，共 8 字节。','DoIP 流式解码。','混用 SOME/IP 和 DoIP 头格式。',1,'doip')
single(13,'DoIP protocol inverse','教学报文选择 Protocol Version=0x02，其逐位取反版本字段为多少？','0xFD',[('0x02','反版本不是版本本身。'),('0xFE','这是 0x01 的逐位取反。'),('0xFF','只有 0x00 的逐位取反为 0xFF。')],'8 位逐位取反：0x02 XOR 0xFF = 0xFD。题设选择版本 0x02，不表示所有标准版本都强制使用同一个版本值。','通用头同步模式校验。','把版本号写成不可变平台常量。',2,'doip')
multi(13,'DoIP acknowledgments','哪些确认的层级区分是正确的？（多选）',[('TCP ACK 反映字节流接收进度',True,'不包含 UDS 业务执行结果。'),('DoIP diagnostic ACK 属于 DoIP 层',True,'不等于服务肯定响应。'),('UDS 肯定响应表达该服务的成功语义',True,'仍应根据服务内容确认结果范围。'),('三种 ACK 都证明固件已通过 Secure Boot',False,'安全启动在重启验证链的独立阶段。')],'传输交付、DoIP 消息接受和 UDS 服务结果必须分开记录。','诊断工具状态显示。','任何一个 ACK 都显示“刷写全部成功”。',3,'doip')
multi(13,'DoIP connection sequence','常见 DoIP 诊断连接需要关注哪些阶段？（多选）',[('IP 可达与车辆识别',True,'先确认网络与候选实体。'),('TCP 建连及 Routing Activation',True,'TCP 建立不代表诊断路由已允许。'),('目标逻辑地址与诊断路由',True,'IP 可达仍可能路由至错误 ECU。'),('跳过所有路由激活直接假定任意地址可诊断',False,'路由访问存在协议和配置条件。')],'按分层阶段采证据；TLS 与认证要求依版本/profile 和项目部署核对。','DoIP 测试台架。','把 Ping 成功等同于诊断通道建立。',3,'doip')
boolean(13,'Extended addressing','ISO-TP extended addressing 是指使用 29 位 CAN ID，因此与 CAN payload 字节无关。',False,'ISO-TP 扩展寻址格式使用额外地址字节；CAN 11/29 位标识符宽度是另一个维度。需分别配置 CAN ID 类型和 TP 地址格式。','寻址模式集成。','把 Extended CAN ID 和 TP extended addressing 混同。')
boolean(13,'DoIP over TCP framing','由于 DoIP 使用 TCP，客户端一次 recv 必然刚好对应一条 DoIP 消息。',False,'TCP 不保留应用边界。接收端需累积至少 8 字节通用头，再依据 Payload Length 处理半包和连续消息，并限制最大长度。','DoIP 接收源码审查。','忽略拆包导致大报文偶发失败。',3,'doip')
calc(13,'ISO-TP CF count','Classical CAN 正常寻址，20 字节 UDS 数据，FF 带 6 字节，每个 CF 最多 7 字节，需多少个 CF？',2,'CF=ceil((20-6)/7)','FF 后剩余 14 字节，每 CF 7 字节，需 2 个 CF。这里只数数据分片，不包含 FC；不适用 CAN FD 或额外地址开销。','ISO-TP 分段练习。','把 FF、FC 与 CF 数量混为一个答案。')
calc(13,'DoIP frame size','教学 DoIP diagnostic message：源逻辑地址2字节、目标逻辑地址2字节、UDS3字节，含通用头的消息总长是多少字节？',15,'Total=8+2+2+3','Payload Length 为 7；通用头 8 字节，加起来 15。以太网/IP/TCP 头不计入本题。','分层长度验证。','Payload Length 内错误加入 8 字节通用头。','doip')
essay(13,'ISO-TP trace decode','Classical CAN 正常寻址 trace：10 14 AA BB CC DD EE FF → 30 00 05 → 21 01 02 03 04 05 06 07。解释三帧。','10 14 为 FF，声明总应用长度 0x14=20，首帧携带 6 字节；30 00 05 为 CTS，BS=0 表示本次不按固定块等待额外 FC，STmin=5 ms；21 为序列号1的 CF。仍需下一 CF 才凑齐 20 字节。',['FF长度/首段','FC参数','CF序号和未完成状态'],'CAN ID/填充未展示的教学 trace。','把 BS=0 当成禁止发送。',3,'can',traceData='10 14 AA BB CC DD EE FF\n30 00 05\n21 01 02 03 04 05 06 07')
essay(13,'Missing FC diagnosis','发送 FF 后没有 CF，也看不到 FC，优先排查什么？','核对接收端是否识别 FF、RX/TX CAN ID 与寻址字节、声明长度和缓冲能力；检查接收状态与 FC 发送路径。若 FC 未上线，不能直接说发送方违反 STmin。',['接收与寻址','缓冲/长度','FC路径证据'],'大 DID 响应停在首帧。','只延长 UDS P2 而忽略传输阻塞。',4,'troubleshooting')
essay(13,'CF sequence gap','ISO-TP CF 序列从 0x21 直接跳到 0x23，应如何处理和取证？','在同一重组上下文中这是序号缺口，需按所用栈的错误策略中止/报告传输，不能拼接成看似完整 UDS。对比双端 CAN trace 和接收队列，区分线上丢帧与观测丢帧。',['识别缺口','不盲目拼接','双端/观测证据'],'刷写偶发失败。','以为 CAN 有 CRC 就不会发生应用可见缺段。',4,'can',traceData='CF:21 ...\nCF:23 ...')
essay(13,'STmin microsecond encoding','为什么不能把 FC 的 STmin=0xF3 直接理解为 243 ms？','该字段有分段编码，0xF1 至 0xF9 表示 100 至 900 微秒，因此 0xF3 为 300 微秒；其他保留编码按规范处理。定时精度和实际发送能力需另外验证。',['特殊编码范围','0xF3=300us','实现时序验证'],'ISO-TP 工具解码。','把所有字段都按无符号毫秒直接显示。',3)
essay(13,'ISO-TP socket payload','Linux CAN_ISOTP socket 的 write/read 通常是否要求应用自行加 PCI？','通常不需要，应用传送/接收的是 ISO-TP 应用负载，CAN ID/地址与 PCI 由栈按绑定和选项处理。它与 CAN_RAW 的使用方式不同；用错接口会导致双重封装。',['应用负载接口','配置与栈封装','区别CAN_RAW'],'Linux 诊断工具开发。','把手工 ISO-TP 帧直接 write 给 CAN_ISOTP。',2,'code',codeBlock='s = socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP);\n// bind rx_id/tx_id, then write UDS payload',language='c')
essay(13,'DoIP header decode','解析 02 FD 80 01 00 00 00 07 0E 00 10 01 22 F1 90。解释头和 UDS。','版本02与反版本FD匹配，Payload Type 0x8001 为诊断消息，Payload Length=7；源地址0x0E00、目标0x1001，UDS 为22 F1 90。地址仅是教学假设，DID含义应按适用定义核对。',['通用头字段','逻辑地址','UDS与总长15'],'十六进制 DoIP 解码。','把逻辑地址解释成 IPv4 地址。',3,'ethernet','doip',packetData='02 FD 80 01 00 00 00 07 0E 00 10 01 22 F1 90')
essay(13,'DoIP logical routing','DoIP gateway TCP 已建立，目标 ECU 诊断仍无响应，如何分层排查？','先验证 Routing Activation 与 tester 源地址授权，再核对目标逻辑地址映射、网关到后端 CAN/以太网路径和 ECU 状态。记录 DoIP ACK/NACK、后端 TP 和 UDS 时间线，不把前端连通当成后端可达。',['路由激活','地址与后端','分层确认'],'DoIP 转 CAN 网关。','把网关 IP 地址当成所有后端 ECU 地址。',4,'troubleshooting','doip')
essay(13,'DoIP Alive Check','DoIP Alive Check 与 UDS TesterPresent 分别验证什么，能否相互替代？','Alive Check 关联 DoIP 连接/诊断客户端存活管理，TesterPresent 属于 UDS 会话活动。两者层级和状态不同，除非项目有明确映射，不能用一种消息替代另一种定时维护。',['连接与会话层级','不同定时状态','项目映射边界'],'长连接诊断客户端。','有 TCP keepalive 就永远不会丢诊断会话。',3,ref='doip')
essay(13,'Functional ISO-TP limitation','功能寻址请求为什么不能不加分析地复用物理寻址的多帧接收流程？','功能寻址可能有多个接收方，流控与响应竞争需要特殊规则和支持限制。应核对所用 ISO-TP 版本、栈选项与服务寻址限制，禁止用一个物理地址上下文盲目重组多个服务器的数据。',['一对多问题','版本/栈限制','独立响应上下文'],'多 ECU 功能请求设计。','把物理寻址代码仅改一个 CAN ID 就投入使用。',4)
essay(13,'Transport timeout layering','UDS P2 超时和 ISO-TP 等待 FC 超时应如何分别报告？','为每层记录清晰的起止事件、等待对象和错误原因。FC 超时是传输无法继续，UDS P2 是应用响应时序维度；对齐时间线后上报真实首个故障，避免全部归为“ECU无响应”。',['分层计时','首个故障','可诊断错误信息'],'诊断工具日志设计。','一个通用 timeout 字符串覆盖所有失败。',4,'requirement')
essay(13,'DoIP length hardening','DoIP 头声称 Payload Length=0xFFFFFFF0，但配置最大消息只有 64 KiB。接收端应如何处理？','先在分配和加法前校验声明长度、消息类型最小长度与配置上限，按协议错误策略拒绝并清理连接状态。不能直接分配近 4 GiB 或发生整数溢出后按小缓冲读取。',['分配前检查','加法溢出','有界拒绝与状态清理'],'外部诊断输入安全。','TCP可靠所以相信一切应用长度。',5,'code','doip',codeBlock='uint32_t n = read_be32(header + 4);\n// unsafe: malloc(n + 8) without bound checks',language='c')

# 14 Flashing and OTA — protocols plus explicitly bounded update models.
single(14,'RequestDownload vs TransferData','UDS 刷写中，0x34 与 0x36 的基本职责区别是什么？','0x34 协商下载，0x36 传送数据块',[('二者都是 ECUReset','复位对应0x11，不是这两个服务。'),('0x34只发送CAN ACK','它是UDS服务而非CAN确认。'),('0x36只验证TLS证书','传输块服务不等于TLS认证。')],'RequestDownload 建立下载参数与允许块长度等上下文，TransferData 执行实际块传输；擦除与镜像校验可能通过独立流程完成。','刷写时序阅读。','把 RequestDownload 肯定响应当镜像已经写完。',1,ref=REF[12])
single(14,'TransferExit','RequestTransferExit 的成功响应最直接说明什么？','该传输结束请求按服务约定成功处理',[('所有芯片都已完成安全启动','重启与安全启动是后续阶段。'),('无需做镜像校验','是否及如何校验须按流程定义。'),('后续依赖必然兼容','兼容性不是单个传输服务自动保证。')],'结束传输不等于全部升级验收。需区分写入、镜像验证、依赖检查、启动和健康确认。','刷写工具成功判据。','收到0x77立刻显示整车升级完成。',2,ref=REF[12])
single(14,'Hash vs signature','对抗攻击者篡改固件时，仅随镜像附上可一同替换的 SHA-256 值是否足够？','不足，还需可信的真实性验证机制',[('足够，因为哈希天然保密','哈希不依赖秘密，攻击者可重算。'),('足够，因为文件扩展名是bin','扩展名没有真实性保证。'),('只要走CAN就足够','传输总线类型不构成固件认证。')],'哈希检测内容差异，数字签名等机制将内容与可信发布者绑定；密钥管理和信任根仍需设计。','安全刷写设计。','把完整性摘要当成发布者认证。',2)
single(14,'A/B update','A/B 分区升级的常见设计目标是什么？','在升级或试启动失败时保留可恢复的旧镜像',[('任何时候都无需额外Flash','双镜像通常需要额外存储及元数据。'),('不需要考虑电源中断','切换元数据和写入仍需断电设计。'),('新镜像必然没有软件bug','分区机制不证明功能正确。')],'A/B 提供镜像冗余基础；是否能恢复仍取决于切换原子性、验证和确认策略。','ADCU OTA容错。','有两个分区就声称断电绝不变砖。',1)
single(14,'Anti-rollback','Anti-rollback 主要防止什么？','未经授权降到已知较旧安全状态的软件',[('所有新版本功能故障','新版本仍可能有缺陷。'),('传输层丢包','丢包由传输和重试等机制处理。'),('任何合法应急恢复','安全策略可设计受控恢复，但必须授权并验证。')],'防回滚依赖可信版本/安全计数和策略，不应与运行失败后的受控恢复回退混为一谈。','安全更新策略。','把功能回退和攻击性降级当成同一个无条件操作。',2)
single(14,'Delta update precondition','应用差分包前为何要核对基线镜像身份？','差分转换依赖特定的原始内容',[('差分包总能作用任意版本','基线不同可能产生错误镜像。'),('文件名相同就足够','文件名不能证明内容一致。'),('只看蓄电池颜色','与镜像基线无关。')],'验证基线哈希/版本后应用差分，再验证完整输出镜像，避免把“补丁执行成功”当作最终镜像正确。','节省下载量的OTA。','仅验证补丁包而不验证重建结果。',3,ref=('Uptane standard 1.0.0','https://uptane.org/docs/1.0.0/standard/uptane-standard'))
single(14,'Programming preconditions','刷写所需电压范围和允许车速应从哪里获取？','项目/OEM编程与电源安全需求',[('所有ECU固定同一电压和车速阈值','具体硬件和项目约束不同。'),('任意网络教程的示例值','示例不能构成项目验收规范。'),('从UDS SID高四位直接算出','SID不编码此类业务阈值。')],'UDS提供服务机制，编程前提涉及硬件、功能安全、能源和OEM策略；阈值必须有明确依据。','维修刷写前提检查。','把教学电压数值写成行业强制标准。',1,ref=REF[12])
single(14,'Image confirmation','试启动新镜像后为何需要健康确认，不能在跳转前就无条件标记成功？','要检测新镜像能否完成关键启动和健康检查',[('跳转指令本身证明全部业务正常','跳转后仍可能崩溃或卡死。'),('文件大小相等即可证明正常','大小不证明内容或运行健康。'),('确认只用于改变下载速度','它是更新状态管理而非带宽控制。')],'确认点需在足够的启动/健康证据后设置，同时有界，避免坏镜像被永久确认。','MCUboot式试启动教学模型。','过早确认导致自动回退机制失效。',3)
multi(14,'Power-loss resilient update','断电恢复设计应考虑哪些状态？（多选）',[('擦除/写入中途',True,'旧数据已破坏而新镜像未完整时需恢复路径。'),('元数据/启动槽切换中途',True,'切换状态必须可判定并防止双坏。'),('试启动未确认',True,'应有受控回退或恢复机制。'),('只在下载开始前测一次供电即可覆盖全部断电',False,'供电中断可发生在任意更新阶段。')],'故障注入应覆盖每个持久化状态边界；冗余和原子提交必须结合介质特性验证。','OTA断电测试矩阵。','仅把拔线前后成功启动作为全部覆盖。',4)
multi(14,'Flashing success evidence','声明刷写完整成功时，哪些证据常需纳入项目验收？（多选）',[('传输和写入结果',True,'证明数据已按流程交付与写入。'),('镜像真实性/完整性与依赖检查',True,'证明可接受镜像及兼容组合。'),('重启版本及关键健康状态',True,'证明新软件实际运行且达到验收条件。'),('只要最后一个TCP ACK到达就足够',False,'该确认不涵盖以上业务与启动结果。')],'按项目定义把各阶段成功串成可追踪的更新状态，保留失败原因。','刷写工具报告设计。','把单一底层ACK标成升级成功。',3)
boolean(14,'Secure Boot vs programming','Flash写入校验通过，足以证明Secure Boot将接受该镜像。',False,'写入校验与启动真实性、版本、布局及依赖验证不同。镜像可能完整但签名不可信、目标不匹配或被防回滚拒绝。','刷写后不启动故障。','把CRC正确与安全启动通过等同。')
boolean(14,'OTA full vs delta','完整镜像包与差分包都应在安装后验证最终目标镜像，而不能只看下载文件传输成功。',True,'下载完整性不等于最终存储内容正确，差分还依赖基线和转换。验证目标镜像并遵循签名/信任策略，才能进入受控激活。','更新验证边界。','传输完成就跳过最终镜像验证。')
calc(14,'TransferData block count','教学模型：镜像1024字节，每个TransferData可携带250字节纯镜像数据（SID/BSC已另计），需要多少块？',5,'Blocks=ceil(1024/250)','4块只能传1000字节，还剩24字节，因此需要5块。真实最大块长度的定义需确认是否包含SID和BSC。','下载进度计算。','用整除向下取整漏掉最后短块。',ref=REF[12])
calc(14,'Flashing lower-bound duration','教学模型：镜像2 MiB，有效应用吞吐256 KiB/s，不计擦除校验重启，理想传输耗时多少秒？',8,'T=(2*1024 KiB)/(256 KiB/s)','2 MiB=2048 KiB，2048/256=8 s。这是有效应用吞吐假设，不能用总线标称bitrate直接代替。','刷写性能预算。','混用MiB、MB、bit和byte。')
essay(14,'Programming sequence','描述一个常见UDS编程流程，并说明哪些步骤不能宣称所有ECU固定相同。','常见流程包含前提检查、会话/授权、擦除、下载协商、数据传输、传输结束、镜像/依赖验证、复位与版本健康确认。具体顺序、RID、算法、时间和是否使用各步骤由项目规范确定。',['主要阶段','项目差异','重启验收'],'编程流程教学模型。','把一个供应商刷写脚本作为所有OEM标准时序。',3,'scenario',ref=REF[12])
essay(14,'Block Sequence Counter','TransferData的BSC与ISO-TP CF序号有什么区别？','BSC是UDS传输数据块的序号，CF序号是单个ISO-TP消息内部的分片顺序；一个UDS块可能由多个CF承载。应分别维护两层状态与重传规则，不能互相替代。',['应用块/传输分片区别','一块可多帧','状态与重传分开'],'CAN刷写解码。','把每个CF都当成新的TransferData块。',3,ref=REF[12])
essay(14,'Interrupted download recovery','刷写中掉电后ECU只进入bootloader，不能启动应用。应如何制定恢复而不扩大损坏？','先确认供电稳定、bootloader与恢复通道可用，再读取更新状态/分区和错误原因；按已验证流程重传或选回有效镜像，保护信任根和恢复代码。不能盲目擦除所有分区。',['恢复通道','状态证据','保护关键区域'],'失败刷写恢复。','遇到无法启动就擦除包括bootloader的全部Flash。',4,'troubleshooting')
essay(14,'Sleep inhibition ownership','升级时禁止休眠应如何管理，才能防止失败后永久耗电？','使用有所有者与生命周期的升级保留请求，定义正常完成、取消、通信断开、超时和进程崩溃后的释放/接管规则。与电源管理确认状态，故障时先保证写入安全再退出保留。',['保留所有者','所有退出路径','安全释放时机'],'OTA与Power Management联调。','只加一个全局禁止休眠位却不设计清除路径。',4,'requirement')
essay(14,'Multiple ECU compatibility','两个ECU各自签名有效，但更新一半后功能异常，可能是什么问题？','单镜像真实性不保证版本组合兼容。检查依赖清单、接口版本和激活事务，设计下载/安装/激活分阶段与失败回退，避免部分包生效导致mix-and-match状态。',['签名与兼容分开','依赖和激活','部分更新恢复'],'多ECU协同升级。','每个包签名通过就认为整车组合正确。',5,'scenario',ref=('Uptane threat model','https://uptane.org/docs/1.0.0/standard/uptane-standard'))
essay(14,'Anti-rollback commit timing','为什么安全计数器递增与新镜像健康确认之间必须有明确策略？','若在新镜像可恢复性未确认前不可逆提高计数，旧镜像可能被拒绝，破坏预期回退；若随意推迟又可能留下攻击窗口。结合信任存储、恢复镜像和确认边界设计，并做断电注入验证。',['不可逆状态影响','可恢复性与安全权衡','断电边界验证'],'受信任计数器更新设计。','把普通版本号修改等同于可靠安全计数提交。',5)
essay(14,'OTA campaign vs ECU install','OTA Campaign显示“已下发”能否作为单台ECU安装成功的证明？','不能。云端分发、车端下载、校验、安装、激活和健康确认是不同状态。报告需绑定车辆/ECU身份、目标版本、阶段时间与可验证结果，支持重复回报和离线恢复。',['分发与安装区分','身份/版本/阶段','幂等与恢复'],'OTA状态看板。','用服务器发送成功代替ECU运行证据。',3,'requirement',ref=('Uptane deployment best practices','https://uptane.org/papers/V2.1.0_uptane_deploy.html'))
essay(14,'Flash wear and retry','失败后无限重擦写同一个Flash扇区有哪些风险，如何约束？','Flash擦写寿命和耗时有限，无限重试会放大磨损、供电风险和卡死。需按器件资料设置有界重试、错误分类和恢复路径，记录累计失败，不把硬件异常靠无限循环掩盖。',['寿命与耗时','有界重试','错误分类及恢复'],'Flash驱动异常策略。','假定NOR/NAND具有无限擦写次数。',4,'troubleshooting')
essay(14,'Verification TOCTOU','新镜像签名验证后仍可被非授权任务修改，安全启动链存在哪类问题？','验证与使用之间的内容可能变化，构成TOCTOU风险。需保护镜像存储与元数据、约束写权限，并在信任边界要求的时点验证实际执行内容，不能仅缓存一次“已验证”标志。',['验证到使用窗口','存储/权限保护','可信执行内容'],'Bootloader与应用权限审查。','验证一次就永久信任可改写存储。',4,'code',codeBlock='verify_signature(slot);\nallow_untrusted_write(slot);\nboot(slot);',language='c')
essay(14,'LiDAR firmware update','外部LiDAR升级与ADCU本体升级并行时，应评审哪些系统风险？','核对通信和供电带宽、升级接口依赖、重启时传感器可用性、版本兼容与失败恢复。明确车辆功能降级/禁止条件，避免ADCU重启切断LiDAR写入，按设备厂商流程验收版本健康。',['供电/通信依赖','功能可用性','设备恢复与验收'],'跨设备升级编排。','把外设升级当成普通文件复制。',4,'scenario')
essay(14,'OTA test matrix','为A/B更新列出至少三种必须验证的异常边界，并给出成功判据。','测试下载截断、非活动槽写入中断、启动槽提交中断、新镜像试启动失败和版本依赖不匹配。成功判据是设备能选择有效可信镜像或进入受控恢复，并报告可定位状态，不要求所有场景都强行运行新版本。',['多阶段异常','有效可信/恢复判据','错误可追踪'],'教学A/B状态机故障注入。','只测正常更新一次就声明断电安全。',4,'requirement')

def write():
    out=ROOT/'data'/'chapters'; out.mkdir(parents=True,exist_ok=True)
    for c, rows in BANK.items():
        assert len(rows)==25,(c,len(rows))
        for i,r in enumerate(rows):
            r['relatedQuestionIds']=[rows[(i+1)%len(rows)]['id']]
        merge_batch(out/f'ch{c:02}.json', rows)
        print(f'ch{c:02}: {len(rows)} questions')

if __name__=='__main__':
    write()
