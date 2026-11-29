"""Author round 03 networking/diagnostics additions without touching the live bank."""
from pathlib import Path
import hashlib
import json
import math
import random

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = []
CHECKS = []
COUNTERS = {}
SOURCES = {
    'ip': ('IETF RFC 791 (1981), Internet Header Format / Fragmentation', 'https://www.rfc-editor.org/rfc/rfc791.html'),
    'tcp': ('IETF RFC 9293 (2022), Sequence Numbers / Acknowledgment', 'https://www.rfc-editor.org/rfc/rfc9293.html'),
    'udp': ('IETF RFC 768 (1980), User Datagram Protocol', 'https://www.rfc-editor.org/rfc/rfc768.html'),
    'recv': ('Linux man-pages recv(2), recvmsg / MSG_TRUNC', 'https://man7.org/linux/man-pages/man2/recvmsg.2.html'),
    'bridge': ('Linux kernel documentation, Ethernet Bridging / VLAN filtering (accessed 2026-11-28)', 'https://docs.kernel.org/networking/bridge.html'),
    'packet': ('Linux kernel documentation, Segmentation Offloads (accessed 2026-11-28)', 'https://docs.kernel.org/networking/segmentation-offloads.html'),
    'someip': ('AUTOSAR Foundation R21-11, SOME/IP Protocol Specification', 'https://www.autosar.org/fileadmin/standards/R21-11/FO/AUTOSAR_PRS_SOMEIPProtocol.pdf'),
    'sd': ('AUTOSAR Foundation R22-11, SOME/IP Service Discovery Protocol', 'https://www.autosar.org/fileadmin/standards/R22-11/FO/AUTOSAR_PRS_SOMEIPServiceDiscoveryProtocol.pdf'),
    'dcm': ('AUTOSAR Classic R22-11, Diagnostic Communication Manager', 'https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_DiagnosticCommunicationManager.pdf'),
    'isotp': ('Linux kernel documentation, ISO 15765-2 (uses ISO 15765-2:2024; accessed 2026-11-28)', 'https://docs.kernel.org/networking/iso15765-2.html'),
    'doip': ('AUTOSAR Classic R22-11, Diagnostic over IP', 'https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_SWS_DiagnosticOverIP.pdf'),
}
TERMS = {
    'IHL': ('Internet Header Length', 'IPv4 首部长度字段，单位为 32 位字；解析传输层偏移时必须使用实际值。'),
    'IPv4': ('Internet Protocol version 4', '在 IP 层提供寻址和分组传输的协议；分片字段需要结合首部和总长度解释。'),
    'ACK': ('Acknowledgment', 'TCP 累计确认指出接收方下一期待的序列号；不等同于业务处理成功。'),
    'UDP': ('User Datagram Protocol', '保留数据报边界的传输层协议，应用需处理截断、丢失和业务新鲜度。'),
    'FDB': ('Forwarding Database', '网桥按 MAC 地址与 VLAN 等上下文维护的转发表，用于选择二层出口。'),
    'GSO': ('Generic Segmentation Offload', 'Linux 允许较大分组在较后阶段进行分段的机制，主机抓包位置会影响所见分组。'),
    'TCI': ('Tag Control Information', '802.1Q 标签中的控制字段，包含 PCP、DEI 和 VID。'),
    'SOME/IP': ('Scalable service-Oriented MiddlewarE over IP', '以服务、方法和事件为基础的车载通信协议，需按配置的接口模型解释负载。'),
    'SOME/IP-TP': ('SOME/IP Transport Protocol', 'SOME/IP 对 UDP 消息进行分段和重组的协议扩展，含偏移与 More Segments 标志。'),
    'SD': ('Service Discovery', '用于发现服务和管理事件组订阅等控制信息的协议，缓存信息具有 TTL。'),
    'TTL': ('Time To Live', '本题指 SD 条目在最后一次有效刷新后的生存时间，而非 IPv4 跳数。'),
    'UDS': ('Unified Diagnostic Services', '诊断应用层服务，服务相关字段必须按该服务的格式和 ECU 配置解释。'),
    'DID': ('Data Identifier', 'UDS 数据标识符，响应记录的长度和编码需要来自对应 ECU 的诊断描述。'),
    'SPRMIB': ('Suppress Positive Response Message Indication Bit', '支持该机制的带子功能服务中，子功能字节的 bit7 用于请求抑制肯定响应。'),
    'P2*': ('Enhanced Diagnostic Response Timing', '收到 ResponsePending 后使用的扩展响应等待参数，不是项目总执行时限的替代品。'),
    'RID': ('Routine Identifier', 'RoutineControl 服务的例程标识符；例程结果记录由接口定义。'),
    'ISO-TP': ('ISO 15765-2 Transport Protocol', '在 CAN 上把诊断 PDU 映射为单帧或多帧，并提供流控与重组。'),
    'BS': ('Block Size', '流控允许连续发送的 CF 数量；0 表示此流控不要求按块再次等待。'),
    'DoIP': ('Diagnostic communication over Internet Protocol', '通过 IP 网络承载诊断通信，通用首部、路由激活和诊断应用层具有不同职责。'),
}


def add(ch, kind, title, question, choices, explanation, context, points, mistakes,
        sources, terms, difficulty=4, check=None, **extras):
    COUNTERS[ch] = COUNTERS.get(ch, 0) + 1
    qid = f'{ch}-r03-{COUNTERS[ch]:03d}'
    # Shuffle complete (text, truth, reason) tuples; explanations cannot drift from choices.
    choices = list(choices)
    if kind != 'boolean':
        seed = int(hashlib.sha256(qid.encode()).hexdigest(), 16)
        random.Random(seed).shuffle(choices)
    labels = 'ABCDEFGH'
    options = {labels[i]: item[0] for i, item in enumerate(choices)}
    answers = [labels[i] for i, item in enumerate(choices) if item[1]]
    row = {
        'id': qid, 'chapterId': ch, 'subchapterId': ch + '-s3',
        'type': kind, 'difficulty': difficulty, 'title': title, 'question': question,
        'options': options, 'answers': answers, 'explanation': explanation,
        'optionExplanations': {labels[i]: item[2] for i, item in enumerate(choices)},
        'engineeringContext': context, 'knowledgePoints': points,
        'commonMistakes': mistakes,
        'terminology': [{'term': t, 'fullName': TERMS[t][0], 'definition': TERMS[t][1]} for t in terms],
        'references': [{'title': SOURCES[s][0], 'url': SOURCES[s][1]} for s in sources],
        'relatedQuestionIds': [], 'tags': ['r03', '工程推理', *points[:2]],
        'estimatedTime': 100 if kind != 'boolean' else 65, 'version': '1.2.0',
        'verificationStatus': 'verified', **extras,
    }
    QUESTIONS.append(row)
    if check:
        CHECKS.append({'questionId': qid, **check})
    return row


def single(ch, title, question, right, wrong, explanation, context, points, mistakes, sources, terms, **kw):
    return add(ch, 'single', title, question, [(right[0], True, right[1]), *[(t, False, r) for t, r in wrong]], explanation, context, points, mistakes, sources, terms, **kw)


def multi(ch, title, question, choices, explanation, context, points, mistakes, sources, terms, **kw):
    return add(ch, 'multiple', title, question, choices, explanation, context, points, mistakes, sources, terms, **kw)


def boolean(ch, title, question, truth, explanation, context, points, mistakes, sources, terms, **kw):
    return add(ch, 'boolean', title, question,
               [('正确', truth, explanation if truth else '该判断忽略了题设中的边界；' + explanation),
                ('错误', not truth, explanation if not truth else '题设条件下该结论成立；' + explanation)],
               explanation, context, points, mistakes, sources, terms, **kw)


def numeric(inputs, expression, expected, reason):
    return {'inputs': inputs, 'expression': expression, 'expected': expected, 'tolerance': 1e-8, 'reason': reason}


def chapter08():
    ch = 'ch08'
    single(ch, '带 VLAN 和 IPv4 Options 的 UDP 偏移',
        '解析器从以太网目的 MAC 的第一个字节计偏移 0。抓到一个仅含一层 802.1Q 标签的 Ethernet II 帧；基础以太网首部 14 字节，标签增加 4 字节，IPv4 首字节为 0x47，且未分片。UDP 首部的起始偏移是多少？',
        ('46', 'IHL=7，IPv4 首部为 28 字节；14+4+28=46。'),
        [('38', '38 使用了固定 20 字节 IPv4 首部，漏掉 Options。'), ('42', '42 既不是完整带标签偏移，也未使用实际 IHL。'), ('50', '50 比实际值多计一层 4 字节标签，题设只有一层。')],
        '从二层类型链确定网络层起点，再用 IHL×4 获取实际 IPv4 首部长度。传输层定位不能硬编码为常见的 14+20。',
        '网关离线 PCAP 解码器遇到带 IPv4 Options 的诊断流量时，需要同时处理标签和变长首部。',
        ['分层报文偏移', 'IPv4 Options'], ['把 IHL 当字节数', '默认所有 IPv4 首部均为 20 字节'], ['ip'], ['IHL', 'TCI'],
        check=numeric({'ethernet':14,'tag':4,'ihl':7,'word':4}, 'ethernet + tag + ihl * word', 46, '从以太网起点计算 UDP 首部的字节偏移。'))
    single(ch, '分片范围与原始负载坐标',
        '某 IPv4 分片的 Fragment Offset=185，IHL=5，Total Length=340。按原始 IP 数据负载的第一个字节编号为 0，该分片携带的数据覆盖哪个区间？忽略额外封装。',
        ('[1480, 1800)，即字节 1480～1799', '偏移单位为 8 字节；负载长 340−20=320，区间起点 1480、终点 1800。'),
        [('[185, 505)', '把 Fragment Offset 误当字节偏移。'), ('[1480, 1820)', '把 IPv4 首部 20 字节也计入重组数据范围。'), ('[1500, 1820)', '分片偏移以原始 IP 数据部分为基准，不应再加本片首部。')],
        '分片位置由 Offset×8 给出；每片数据长度为 Total Length−IHL×4。重组坐标不包括各分片自己的 IP 首部。',
        '检查重组空洞和重叠时，需要统一使用原始数据负载坐标，避免把本片首部混入范围。',
        ['IPv4 分片范围', '抓包重组'], ['偏移单位误用', '把分片首部加入原始负载坐标'], ['ip'], ['IPv4', 'IHL'],
        check=numeric({'offset':185,'unit':8,'total':340,'ihl':5,'word':4}, 'offset * unit + total - ihl * word', 1800, '终点为排他上界；起点 185×8=1480，长度 320。'))
    single(ch, '乱序缓存与累计 ACK',
        'TCP 接收方下一期待序列号是 1000。先收到并接受 [1000,1500)，再乱序收到并缓存 [2000,2500)，随后收到 [1500,2000)。无 SYN/FIN、无丢弃和重复。最后一段到达后，累计 ACK 应是多少？',
        ('2500', '空洞被填满，已连续接收的范围扩展到 2499，下一期待为 2500。'),
        [('1500', '1500 是空洞尚未填满时的累计 ACK。'), ('2000', '2000 忽略已经缓存且现在可以连续交付的后半段。'), ('3000', '这会把重传或缓存误算成新的序列空间；最高连续末端仅为 2500。')],
        '累计 ACK 取决于从当前接收基点开始的连续数据，不能简单等于本次段尾，也不能把乱序段重复累加。',
        '结合 TCP 乱序抓包判断真实丢包与网络重排序，避免把一次重复 ACK 直接认定为业务失败。',
        ['TCP 乱序重组', '累计确认'], ['ACK 只看最后到达段', '对乱序数据重复累计'], ['tcp'], ['ACK'],
        check=numeric({'base':1000,'first':500,'gap':500,'cached':500}, 'base + first + gap + cached', 2500, '题设三段最终连续且无重叠，累计末端是三段总长度加起始序列。'))
    single(ch, 'TCP 序列号回绕',
        '一个已建立 TCP 连接的数据段从序列号 4294967280 开始，携带 32 字节，未置 SYN/FIN。按 32 位序列空间计算，下一个连续字节的序列号是多少？',
        ('16', '4294967280+32 超过 2^32，模 4294967296 后为 16。'),
        [('15', '15 是该段最后一个字节的序列号，题目问下一字节。'), ('4294967312', '该值未进行 32 位序列空间回绕。'), ('32', '32 忽略了起始序列号并非 0。')],
        'TCP 序列号在模 2^32 空间中运行。分析长时间高吞吐连接时，普通整数的大小比较可能与序列空间先后关系不同。',
        '台架持续传输时序列号回绕是正常现象，抓包脚本不应把它误判成连接重置。',
        ['TCP 序列空间', '整数边界'], ['忽略模运算', '将末字节序列号当下一期待值'], ['tcp'], ['ACK'],
        check=numeric({'start':4294967280,'payload':32,'modulus':4294967296}, '(start + payload) % modulus', 16, '无 SYN/FIN，仅按数据字节推进 32 位序列号。'))
    single(ch, 'UDP 接收截断后的下一次读取',
        'Linux UDP 套接字先排队一个 100 字节数据报，随后排队一个 20 字节数据报。程序第一次 recvmsg 使用 64 字节缓冲区、输入 flags=0，并看到输出 msg_flags 含 MSG_TRUNC。下一次给足缓冲区的 recvmsg 应读取什么？',
        ('第二个 20 字节数据报；首个数据报未拷贝的 36 字节已经丢弃', 'UDP 以数据报为接收单位；一次截断不会把余下部分留成下一条记录。'),
        [('首个数据报剩余的 36 字节', '这是把数据报接收错误地视为可连续读取的字节流。'), ('首报剩余 36 字节与次报 20 字节合计 56 字节', 'UDP 不把这两个数据报拼成一次记录。'), ('重新读出完整的第一个 100 字节数据报', '本次没有 MSG_PEEK；第一次接收已消费该报。')],
        'MSG_TRUNC 告知数据报因缓冲区不足而被截断。题设 flags=0，下一次读取开始于下一个数据报；应增加缓冲区或丢弃业务不完整的首报。',
        '事件接收器出现字段尾部缺失时，先检查 recvmsg 的缓冲区和输出标志，不能靠下一次读取补尾。',
        ['UDP 截断', '接收 API 语义'], ['用 TCP 拼包逻辑修补 UDP 截断', '不检查 msg_flags'], ['recv'], ['UDP'],
        check=numeric({'datagram':100,'buffer':64}, 'datagram - buffer', 36, '计算第一次接收丢弃的字节数；下一条记录由题设独立给出的 20 字节数据报决定。'))
    single(ch, 'IP 长度与以太网填充',
        '未分片 IPv4/UDP 帧在抓包中带有尾部以太网填充。IPv4 Total Length=44，IHL=5，UDP Length=24，且均通过合法性检查。应用应把多少字节视为 UDP 数据，而不是把 IP 后面的全部捕获字节交给业务？',
        ('16 字节', 'UDP Length 包含 8 字节 UDP 首部，故数据为 24−8=16；也等于 44−20−8。'),
        [('24 字节', '24 包含 UDP 首部，并非应用数据长度。'), ('44 字节', '44 还包含 IPv4 和 UDP 首部。'), ('所有以太网载荷减 28 字节', '若直接使用捕获载荷长度，会把以太网填充当作 UDP 数据。')],
        '上层解码必须遵守 IP 总长度和 UDP 长度边界。二层为满足最小帧长度添加的填充不属于 UDP 业务数据。',
        '长度不一致通常导致尾部出现伪字段；分层长度限制比简单使用 PCAP caplen 更可靠。',
        ['嵌套长度边界', '以太网填充'], ['直接使用抓包总长度解析业务', '把 UDP 首部交给业务解析器'], ['ip', 'udp'], ['IPv4', 'UDP'],
        check=numeric({'ipTotal':44,'ihl':5,'word':4,'udpHeader':8}, 'ipTotal - ihl * word - udpHeader', 16, '有效应用负载按 IP/UDP 长度边界计算，不含以太网填充。'))
    single(ch, '节点移口后查哪张表',
        'ECU 的 IP/MAC 均未改变，仅从交换机端口 3 移到端口 7。诊断仪 ARP 表仍正确地将其 IP 映射到同一 MAC，但单播仍被交换机送向端口 3。最直接需要核对和刷新的是哪项？',
        ('该 VLAN 下的 MAC 转发表项以及端口 7 是否收到源 MAC 学习流量', 'ARP 负责 IP→MAC，实际单播出口来自交换机的 MAC/VLAN 转发表。'),
        [('诊断仪到 ECU 的 TCP MSS', 'MSS 不决定二层交换出口端口。'), ('把 ECU IP 改成默认网关地址', '这会制造地址配置问题，不能修正已有 MAC 出口表项。'), ('在 ECU 上重新计算 UDP 校验和', 'UDP 校验和与交换机 MAC 出口选择无关。')],
        '需要区分主机邻居表与交换机 FDB。当前 IP→MAC 映射正确，证据把故障边界进一步指向 MAC/VLAN→端口的转发状态。',
        '台架线束改接但地址不变时，抓两个端口的入出方向并检查静态/动态 FDB，可快速缩小故障范围。',
        ['邻居表与转发表边界', '链路改接诊断'], ['把 ARP 表与 FDB 当同一表', '先改业务传输参数'], ['bridge'], ['FDB'], difficulty=3)
    single(ch, 'PVID 与出口标签的不对称',
        '教学交换机规则：入端口未带标签的帧按 PVID 归类；出口按该 VLAN 的 tagged/untagged 配置发送。ECU 仅接受无标签帧。其端口 PVID=20、VLAN 20 出口却配置 tagged；镜像显示 ECU 上行可到达服务器，下行到 ECU 前都带 VID 20。最有针对性的修正是什么？',
        ('把该 ECU 端口的 VLAN 20 出口改为 untagged，并核对其 VLAN 成员资格', '入端口分类正确，已观察到的失败差异在下行出口标签形态。'),
        [('把 ECU 端口 PVID 改为 1，保持出口 tagged', '这会改变上行分类，仍未解决 ECU 不接受标签的下行问题。'), ('只提高 VLAN 20 的 PCP', '优先级不负责去掉出口 VLAN 标签。'), ('只清空服务器 ARP 缓存', '已证实帧到达 ECU 端口且携带不支持的标签，ARP 不是该证据的直接根因。')],
        'PVID 影响无标签入帧的 VLAN 归属，出口标签策略控制接收端实际看到的帧格式。两者需要分别验证。',
        '把单向通信问题映射到交换机具体方向配置，可避免同时修改多个正确参数。',
        ['VLAN 方向配置', '不对称通信'], ['把 PVID 当出口去标签开关', '用 PCP 修正 VLAN 成员或标签问题'], ['bridge'], ['TCI', 'FDB'])
    single(ch, '显式时钟偏差修正单程时延',
        '教学测量中，发送端时间戳为 100000 μs，接收端为 100180 μs；独立校准已知接收时钟比发送时钟快 120 μs，校准误差忽略。按共同时间轴计算该报文单程时延是多少？',
        ('60 μs', '接收时间需减去 120 μs 的超前量，故 100180−120−100000=60。'),
        [('180 μs', '直接相减混入了两台时钟的偏差。'), ('300 μs', '接收时钟本来超前，不能再把超前量加上。'), ('120 μs', '120 是时钟偏差，不是报文传播和排队时延。')],
        '单程时延比较首先要求统一时钟坐标。题设给出确定的校准关系，故计算成立；现场还需把校准和打点误差纳入误差预算。',
        '跨 ECU 抓包评估实时性时，先校正时钟差，才能把剩余间隔归因于网络或软件路径。',
        ['跨时钟测量', '时延证据'], ['将时钟偏差计入网络延迟', '修正方向反了'], ['tcp'], ['IPv4'],
        check=numeric({'tx':100000,'rx':100180,'rxAhead':120}, 'rx - rxAhead - tx', 60, '纯教学已知校准量计算，不暗示 RFC 9293 规定该时钟模型。'))
    single(ch, '同端口服务绑定地址变化',
        '服务器有接口 A=192.0.2.10 和 B=198.51.100.10。应用日志明确显示 UDP socket 只 bind 到 192.0.2.10:30500。抓包证实从接口 B 到 198.51.100.10:30500 的数据报已通过防火墙进入本机，应用仍无接收。下一项最直接的核对是什么？',
        ('核对该 socket 的本地绑定地址，按设计绑定 B 地址或合适的通配地址', '绑定一个具体本地地址不等于监听本机所有地址；题设已把路径定位到本地分用。'),
        [('把目标端口改成源端口', '无证据表明协议端口反了，且这不会改变本地地址绑定限制。'), ('增大该 UDP socket 的 TCP 接收窗口', 'UDP 不使用 TCP 接收窗口。'), ('只等待 ARP 表老化', '数据报已进入本机，现有证据指向本地 socket 匹配而非邻居解析。')],
        '“端口正确”还不足以保证接收，协议、本地地址和端口共同影响套接字分用。应把监听配置与报文实际目的地址对齐。',
        '多网口域控制器更换网段后，应用仍绑定旧接口地址，是网络已通而进程无数据的一类常见原因。',
        ['套接字本地地址', '多网口分用'], ['只核对端口不核对 IP 绑定', '把主机抓到包当应用已收到包'], ['recv'], ['UDP'])

    multi(ch, '解析变长 IPv4 首部的前置检查',
        '你要修复处理 Ethernet II 中未分片 IPv4/UDP 的 C 解码器。哪些检查直接有助于在读取 UDP 字段前避免越界或错误定位？',
        [('先验证捕获缓冲区足够读取 IPv4 基本首部，再读取 IHL', True, '不能先从不存在的首部读取 IHL。'),
         ('验证 IHL≥5，且 IHL×4 不大于 IP Total Length 和当前可用字节数', True, '首部内部长度和实际缓冲区边界均需成立。'),
         ('验证 Protocol=17，并按实际 IHL 计算 UDP 起点', True, '只有确认上层协议并使用变长首部后，UDP 解码才有依据。'),
         ('只要 EtherType=0x0800，便可固定跳过 20 字节并读取 UDP 端口', False, 'EtherType 只表明 IPv4，不能证明无 Options、未分片或上层为 UDP。')],
        '安全解析按层收紧可用范围：先检查可读取性，再解释长度，最后验证上层类型和起点。单一类型字段不能替代其余检查。',
        '处理非正常或损坏 PCAP 时，解析器应返回明确的不完整/不支持状态，而不是访问错误内存。',
        ['报文解析边界', 'IPv4 首部校验'], ['先读字段再检查长度', '把 IP 类型等同于 UDP'], ['ip'], ['IHL', 'UDP'])
    multi(ch, '主机大包与线上帧的证据链',
        'Linux 发送端主机抓包看见明显大于网口 MTU 的 TCP 大包，交换机镜像口却只见正常大小分段。哪些推断或验证合理？',
        [('主机抓包点可能位于 GSO/TSO 分段之前', True, '卸载机制允许协议栈较早阶段保留大分组。'),
         ('在维护窗口对比卸载开关或不同抓包点，可验证抓包差异来源', True, '改变可控变量并对照线上镜像，能核查分段发生的位置。'),
         ('仅凭发送主机的大包记录，就认定交换机转发了超 MTU 的线上帧', False, '主机观测并不直接等于物理链路实际帧。'),
         ('比较吞吐量时说明抓包点及卸载状态，避免把记录条数直接当线上帧数', True, '分段前后一条与多条记录可能代表同一批业务字节。')],
        '卸载改变主机观测形态，镜像端更接近该链路的实际分段。不同抓包位置的数据可以互证，记录数量不能直接横向比较。',
        '大包告警与网络 MTU 故障要依据线上证据区分；关闭卸载是诊断变量，不应随意变成永久性能配置。',
        ['分段卸载', '抓包位置'], ['把主机 skb 当线上帧', '用记录数直接推算包率'], ['packet'], ['GSO'])
    multi(ch, '多播成员关系与二层转发',
        '启用多播侦听的交换网络中，应用已 bind 到正确 UDP 端口，但目标组的事件仅在发送侧镜像可见。哪些检查能区分主机加入组与交换机转发表的问题？',
        [('核对应用在接收事件的正确网卡上加入目标组', True, '多网卡时组加入接口和事件到达接口需要一致。'),
         ('核对该 VLAN 下交换机多播成员端口和组状态是否正确', True, '侦听转发表可能决定目标多播是否送到接收端口。'),
         ('仅看到 UDP bind 成功就判定主机已加入所有多播组', False, '绑定端口与加入特定接口的多播组是不同操作。'),
         ('沿接收端口镜像检查事件是否真的出交换机，再看主机接收配置', True, '按转发边界逐段收集证据可定位丢失位置。')],
        'UDP 本地端口、主机组成员关系和交换机多播转发状态需要分别核对。发送侧可见仅证明事件进入网络。',
        '跨网口订阅事件时，默认接口选错与侦听成员表错误都可能表现为方法调用正常但事件缺失。',
        ['多播接收接口', '交换机侦听证据'], ['用 bind 代替加入组', '只抓发送侧就判接收侧正常'], ['bridge'], ['UDP', 'FDB'])
    multi(ch, '高优先级标记与端到端延迟',
        '某教学系统只做了“给控制流设置较高 PCP”，尚未验证各跳调度、出口拥塞和端系统处理。关于这份实时性结论，哪些说法成立？',
        [('需要核对每一跳是否把该 PCP 映射到预期队列与调度策略', True, '标记的实际处理依赖端口和队列配置。'),
         ('还应测量端系统发送排队和接收任务处理时间', True, '端到端路径包含网络之外的执行和排队。'),
         ('较高 PCP 自身就能证明所有报文在固定期限内完成业务处理', False, '标记不提供完整的资源、拥塞和应用执行边界。'),
         ('测试应涵盖设计允许的背景流量和突发条件', True, '只有覆盖约束内负载，时延证据才对应设计运行条件。')],
        'PCP 是分类输入；时延结论还需要资源配置、负载假设和端点处理证据。题设并未提供确定上界所需的完整条件。',
        '网络验收报告应把优先级配置与可重复的端到端测试条件联系起来，避免仅据一个标签宣布满足期限。',
        ['优先级与调度', '端到端测量'], ['用优先级标签替代时延证明', '忽略端点执行时间'], ['bridge'], ['TCI'])
    multi(ch, '分片重组需要的上下文',
        '一台抓包分析器同时处理多个 ECU 的 IPv4 分片。哪些做法有助于避免错误拼接？',
        [('按源地址、目的地址、Protocol 和 Identification 关联分片', True, 'IPv4 的重组标识需要组合上下文，不能只看 ID。'),
         ('根据 Fragment Offset 和有效数据长度检测空洞或重叠', True, '位置与长度决定原始负载中哪些区间实际到达。'),
         ('只要 Identification 相同就合并，即便源 IP 不同', False, '不同源可能使用相同 ID，合并会污染重组结果。'),
         ('为未完成重组设置明确的资源和生命周期限制', True, '不完整组不能无限保留；资源策略还应在实现中明确。')],
        '重组依赖流上下文与分片区间。ID 本身不是全网唯一键；实现还需对空洞、异常重叠和未完成组设定处理策略。',
        '多个节点在同一台架复用 ID 时，错误的单字段重组键会生成看似完整但业务校验失败的数据。',
        ['IPv4 重组键', '异常分片管理'], ['把 Identification 当全局唯一值', '未完成重组无限存活'], ['ip'], ['IPv4'])
    multi(ch, '事件更新率与实际链路预算',
        '教学预算规定：某流每 10 ms 发一条消息，每条线上占用按 300 字节计；只计算该流的平均位率，其他流和突发另行验算。哪些做法或结果正确？',
        [('平均每秒 100 条消息', True, '1 秒 / 0.01 秒=100。'),
         ('该流平均占用为 240000 bit/s', True, '100×300×8=240000 bit/s。'),
         ('因为平均只占 0.24 Mbit/s，就可免做突发和队列时延分析', False, '平均值不约束突发、共用出口的排队或端点处理。'),
         ('300 字节是本题明确给定的线上计费模型，不能自动套成所有 SOME/IP 消息长度', True, '实际头部、标签、物理开销随配置和记账口径变化。')],
        '先用明确口径计算平均带宽，再分别评估突发和共享资源。教学模型中的线上字节数已经给定，不再暗加或遗漏头部。',
        '网络负载表应注明业务频率与线上占用口径，平均带宽和期限验证分别有各自作用。',
        ['显式带宽模型', '平均值与突发'], ['位和字节混用', '用平均负载证明最大延迟'], ['udp'], ['UDP'],
        check=numeric({'periodMs':10,'bytes':300,'msPerSecond':1000,'bitsPerByte':8}, 'msPerSecond / periodMs * bytes * bitsPerByte', 240000, '显式给定每消息线上占用，求该流平均 bit/s；不外推时延保证。'))

    boolean(ch, 'IPv4 首部校验和的保护范围',
        '某 IPv4/UDP 报文的 IPv4 首部校验和正确，但尚未核对 UDP 校验和和业务内容。仅这一结果已经足以证明 UDP 应用负载的每个字节都未发生差错。', False,
        'IPv4 首部校验和保护 IPv4 首部，不覆盖 UDP 应用负载。是否存在传输或业务数据差错还需结合相应校验与上层验证。',
        '诊断接收端需区分不同层的校验覆盖范围，避免将“首部合法”记录为业务数据完整。',
        ['校验覆盖范围', '分层验证'], ['把 IP 首部校验当端到端数据校验'], ['ip', 'udp'], ['IPv4', 'UDP'], difficulty=3)
    boolean(ch, 'UDP 零长度记录与 TCP EOF',
        'Linux 上，UDP 套接字成功接收到一个零长度数据报时，recv 可以返回 0。因此，共用接收封装不能把所有协议的返回值 0 都无条件解释为“对端关闭连接”。', True,
        '零长度数据报是 UDP 的合法接收记录；流套接字上的有序关闭与它具有不同语义。共用 API 必须保留套接字类型信息。',
        '通用通信组件同时接收 UDP 发现报文和 TCP 诊断连接时，需要按协议区分返回值含义。',
        ['零长度数据报', '接收返回值语义'], ['将 TCP EOF 规则套到 UDP'], ['recv'], ['UDP'], difficulty=3)
    boolean(ch, '非首分片不能直接读 UDP 端口',
        '某 IPv4 分片的 Protocol=17，但 Fragment Offset 非零。即使本片长度足以读出 4 字节，分析器也不应把本片 IP 首部后的前 4 字节直接认定为 UDP 源端口和目的端口。', True,
        'Protocol 仍表示原始数据报承载 UDP，但非首分片从 UDP 数据报的后续位置开始，其开头并不自动对应 UDP 首部。应先重组或确认原始坐标。',
        '无条件按 Protocol 字段解码传输层，会让后续分片的业务内容被显示为随机端口。',
        ['非首分片解析', '传输层定位'], ['把每片数据起点都当传输层首部'], ['ip'], ['IPv4', 'UDP'])
    boolean(ch, '交换机镜像完整性的限制',
        '一个镜像出口的可用速率低于被同时镜像的多个入口的峰值总速率。此时只要 PCAP 中出现序号缺口，就足以证明业务接收端也漏收了相同报文。', False,
        '镜像汇聚有自己的带宽和缓冲区约束。题设明确出口资源不足，观测路径可成为丢失来源；需要用接收端计数或其他抓包点交叉验证。',
        '满负载网络验收时，先确认镜像资源能够覆盖被观察流量，才能解释丢包率。',
        ['抓包完整性', '证据交叉验证'], ['默认观测路径无限带宽', '直接等同 PCAP 缺口与业务漏收'], ['bridge'], ['FDB'])


def chapter09():
    ch = 'ch09'
    single(ch, 'SOME/IP-TP 偏移字段解码',
        '按 AUTOSAR SOME/IP R21-11，TP 首部的高 28 位是以 16 字节为单位的 Offset，接着 3 位保留位，最低位为 More Segments。收到 TP 首部网络字节序 00 00 12 31，保留位为 0。它表示什么？',
        ('本段从原消息负载偏移 4656 字节开始，后面仍有分段', '0x1231>>4=0x123=291，291×16=4656；最低位为 1。'),
        [('偏移 291 字节，且为最后一段', '291 是提取的字段数值，未乘 16；最低位 1 也不是最后段。'), ('偏移 4657 字节，后面仍有分段', '4657 把最低位标志计入字节偏移。'), ('偏移 4656 字节，且为最后一段', '偏移正确，但 More Segments=1 表示仍有后续。')],
        '应把 Offset 字段值与其 16 字节单位区分开。完整 32 位字去掉低 4 位即可得到字节偏移，但不能连同 More 标志一起相乘或直接使用。',
        '重组器偏移解码错误会导致空洞、重叠或不合理的大分配，必须用原始 TP 字节验证。',
        ['TP 位字段', '重组偏移'], ['把字段值当字节数', '把 More 位并入偏移'], ['someip'], ['SOME/IP-TP'],
        check=numeric({'rawWord':4657,'lowBits':16,'offsetUnit':16}, 'floor(rawWord / lowBits) * offsetUnit', 4656, '0x1231=4657，提取高 28 位后按 16 字节单位还原。'))
    single(ch, 'TP 段数据与 Length 的边界',
        '一个已确认有效的 SOME/IP-TP 报文中，SOME/IP Length=72。固定 SOME/IP 首部为 16 字节，TP 附加首部为 4 字节。该报文携带多少字节的分段数据，不含两种首部？',
        ('60 字节', 'Length 包含固定首部后半部分 8 字节和 TP 首部 4 字节，因此 72−8−4=60。'),
        [('56 字节', '72−16 错把整个固定首部都包含在 Length 中。'), ('64 字节', '72−8 漏掉了 TP 附加首部。'), ('72 字节', 'Length 不是单纯的本段业务数据长度。')],
        '普通 SOME/IP Length 的计数起点不变，启用 TP 后还需要从相应范围中扣除 4 字节 TP 首部。不能把附加首部交给负载反序列化器。',
        '分段重组与业务反序列化应共享清晰的长度定义，避免重组完成后数据开头多出 4 字节。',
        ['TP 长度边界', '首部计数'], ['忘记额外 TP 首部', '误把 Length 当全报文长度'], ['someip'], ['SOME/IP-TP'],
        check=numeric({'length':72,'fixedTail':8,'tpHeader':4}, 'length - fixedTail - tpHeader', 60, 'Length 内扣除固定首部后半段与 TP 首部，得到本段数据。'))
    single(ch, '非最后 TP 段的对齐预算',
        '教学配置已经扣除所有 IP、UDP、SOME/IP 和 TP 首部，留给每个 TP 段“数据部分”的预算为 1450 字节。按 R21-11，非最后段数据长度须为 16 的倍数。满足预算的最大非最后段数据长度是多少？',
        ('1440 字节', 'floor(1450/16)×16=1440；必须向下对齐。'),
        [('1450 字节', '1450 不是 16 的倍数，非最后段不满足对齐。'), ('1456 字节', '1456 虽已对齐，但超过教学预算。'), ('1434 字节', '题设已扣除首部，再扣 16 字节没有依据，且仍未按 16 对齐。')],
        '分段预算与对齐约束需要同时满足。1450 只是本题配置，不是 SOME/IP 或所有以太网链路的通用常数。',
        '修改 MTU 或增加封装后，应重新计算分段数据预算，再按非末段对齐规则选取长度。',
        ['TP 分段对齐', '显式配置预算'], ['向上对齐突破预算', '把教学预算写成规范上限'], ['someip'], ['SOME/IP-TP'],
        check=numeric({'budget':1450,'alignment':16}, 'floor(budget / alignment) * alignment', 1440, '选择预算以内的最大 16 字节倍数。'))
    single(ch, 'SD Offer 刷新后的到期时刻',
        '同一服务实例的有效 Offer 在单调时钟 t=0 s 到达，TTL=5 s；t=3 s 又收到同实例的有效 Offer，TTL=4 s。之后没有刷新、重启或 StopOffer，传输时延忽略。按最近一次 Offer 更新缓存，它在何时到期？',
        ('t=7 s', '第二次有效 Offer 从 t=3 重新给出 4 秒生存期，到期为 7。'),
        [('t=5 s', '这保留了第一次到期时刻，忽略有效刷新。'), ('t=9 s', '不能把两次 TTL 简单相加为累计配额。'), ('t=4 s', 'TTL 是本次到达后的相对生存期，不是统一时钟上的绝对时刻。')],
        '有限 TTL 用于服务缓存的有效生命周期；接收有效的后续 Offer 后，应依据该条目的新 TTL 维护到期状态。',
        '分析周期 Offer 丢失时，需要跟踪最后有效刷新，而不是固定从首次发现起计时。',
        ['SD 缓存刷新', '单调时钟到期'], ['多次 TTL 累加', 'TTL 当绝对时间'], ['sd'], ['TTL', 'SD'],
        check=numeric({'refreshAt':3,'refreshTtl':4}, 'refreshAt + refreshTtl', 7, '题设明确最后一次有效 Offer 刷新为 3 秒，寿命 4 秒。'))
    single(ch, 'SD 两段 Option Run 的索引',
        '某 SD 消息的 Options 数组使用从 0 开始的索引。一个条目给出 Index1=2、Number1=2、Index2=5、Number2=1，且数组有 6 项。这个条目引用哪些 Options？',
        ('索引 2、3、5', '每个 run 从指定索引开始，连续取给定数量；两个 run 的并集为 2、3、5。'),
        [('索引 1、2、4', '这是误用了从 1 开始编号。'), ('索引 2、4、5', 'Number1 是连续数量，不是跳步或末索引。'), ('索引 2、3、4、5', '两个 run 之间的索引 4 没有被引用，不能自动补齐。')],
        'SD 条目用两段索引加数量关联选项，不是用一整段从最小到最大索引的范围。只应读取实际被引用的端点等参数。',
        '同一 SD 包携带多个服务的端点时，错误合并 Options 容易把服务调用发到另一个实例的端口。',
        ['SD Option Run', '条目与端点关联'], ['run 当首尾索引', '跨 run 自动补齐'], ['sd'], ['SD'],
        check={'inputs':{'index1':2,'number1':2,'index2':5,'number2':1,'arrayLength':6}, 'method':'Python standard library: list(range(index1,index1+number1)) + list(range(index2,index2+number2)); validate each index < arrayLength', 'expected':[2,3,5], 'reason':'独立生成两个连续索引段；不把未被引用的索引 4 补入。'})
    single(ch, 'Length 加法前先防回绕',
        '教学 C 解析器用 uint32_t total = length + 8 表示 SOME/IP 总字节数，然后才判断 total<=4096。攻击或损坏报文令 length=0xFFFFFFFC，且加法按无符号 32 位回绕。最直接的缺陷和修正是什么？',
        ('加法会回绕成 4；先验证 length 的合法下限及 length<=4088，再计算总长', '应在加法前用减法界限限制 length，并验证 Length 至少覆盖其固定部分。'),
        [('加法会得到 4294967300，uint32_t 能保留该值，所以原检查可靠', 'uint32_t 不能保留超过 2^32−1 的值。'), ('改用 int32_t 并维持先加后检查，即可保证安全', '有符号溢出不是可靠的修复；需要明确宽度和加法前界限。'), ('只检查 Protocol Version=1 就可以跳过长度上限', '协议版本不约束该输入数值，不能代替资源边界检查。')],
        '长度字段来自外部，不能先在窄整数类型里做不受控加法再比较。4096 为项目资源上限，规范字段范围与实现可接收范围需要分开。',
        '相同漏洞可能导致把巨大的逻辑报文误当成很短记录，并使后续复制或消费游标越界。',
        ['长度整数回绕', '资源上限'], ['先溢出后比较', '靠协议版本保证输入长度'], ['someip'], ['SOME/IP'],
        check=numeric({'length':4294967292,'prefix':8,'modulus':4294967296}, '(length + prefix) % modulus', 4, '按题设 uint32_t 无符号回绕模型复算 total。'))
    single(ch, '循环解帧器消费多少字节',
        'TCP 缓冲区已经包含两个连续完整 SOME/IP 报文。第一条 Length=24，即总长 32。代码把 consume(length) 写成 consume(24)，然后从剩余缓冲区重新读下一个首部。最直接的后果是什么？',
        ('少消费 8 字节，第二轮从第一条消息内部开始，后续解帧错位', 'SOME/IP 总长等于 Length+8；应消费完整第一条的 32 字节。'),
        [('多消费 8 字节，跳过第二条前缀', '24 小于 32，是少消费而非多消费。'), ('只要 TCP 按序交付，第二轮仍会自动跳到第二条边界', 'TCP 不知道业务消息边界，不能纠正应用游标。'), ('只是第一条业务 payload 少 8 字节，与下一条解帧无关', '消费游标本身错误会影响后续每条报文的首部定位。')],
        'Length 的定义应统一用于“等待足够数据”“给负载解码的范围”和“最终消费范围”。三处各自硬编码容易出现固定偏差。',
        '两个报文合并到一次 recv 的测试，可以暴露单报文测试中不明显的消费游标缺陷。',
        ['SOME/IP 增量解帧', '消费游标'], ['把 Length 直接当 total', '认为 TCP 自动恢复业务边界'], ['someip', 'tcp'], ['SOME/IP'],
        check=numeric({'actualTotal':32,'consumed':24}, 'actualTotal - consumed', 8, '第一条报文仍残留 8 字节，第二轮从这些旧字节开始。'))
    single(ch, '仍在飞行的 Request ID 不能复用',
        '同一 SOME/IP 客户端在同一服务端点对同一方法并行发起两次请求。第一条尚未完成，第二条却错误地复用了同一 Client ID 和 Session ID；方法响应没有额外业务流水号。最针对性的修正是什么？',
        ('在请求仍未决时分配不同 Session ID，并维护未决请求与响应匹配表', 'Request ID 相同且其他方法上下文相同时，响应无法可靠区分两次调用。'),
        [('只给两个请求设置不同的 IPv4 TTL', 'TTL 不会作为 SOME/IP 响应相关字段返回并区分调用。'), ('把第一条请求改成 Notification，仍期待原方法的两个响应', 'Notification 不是普通双向方法请求的替代标签。'), ('保留同一 ID，按响应到达顺序必定对应请求发送顺序', '异步并行处理未提供这种顺序保证，现有设计缺少关联依据。')],
        'Request ID 是调用关联的一部分；在同一有效关联域内不能让多个未决调用变得不可区分。按到达顺序猜测属于竞态。',
        '高并发压力测试应覆盖延迟倒置的响应，才能发现客户端 ID 分配器和未决表的问题。',
        ['并行调用关联', 'Session ID 生命周期'], ['用到达顺序替代关联', '未完成请求就复用 ID'], ['someip'], ['SOME/IP'])
    single(ch, '同服务多实例的路由上下文',
        '两个服务实例使用相同 Service ID 和 Method ID，但 SD 为它们公布不同端点。调用侧只保存固定 SOME/IP 首部字段，丢弃所选端点与实例的映射，结果日志无法区分两实例。应补足什么？',
        ('保留 SD 实例到通信端点的映射，并在调用和抓包日志中记录所选端点上下文', '固定 SOME/IP 首部没有 Instance ID 字段，实例选择依赖发现/配置和通信上下文。'),
        [('把 Session ID 的高字节统一解释为标准 Instance ID', '规范未把 Session ID 这样分配；这是擅自重定义字段。'), ('从 Return Code=E_OK 推断是哪一个实例', 'E_OK 表示返回状态，不能标识服务实例。'), ('只记录 Service ID 即可，因为相同服务不允许多个实例', '题设就是多个实例，SD 的 Instance ID 用于区分这一维度。')],
        '业务日志要保留首部之外的路由元数据。重建调用身份时，不能把缺失的实例上下文从无关字段臆测出来。',
        '左右侧执行器或多个传感器提供相同接口时，实例端点映射是定位“请求发错对象”的关键证据。',
        ['实例与端点映射', '协议元数据日志'], ['在 Session ID 中虚构标准实例字段', '只按 Service ID 归档所有调用'], ['someip', 'sd'], ['SOME/IP', 'SD'])
    single(ch, '教学字符串字段按字节计长',
        '教学 SOME/IP 业务负载明确定义为“2 字节大端无符号长度 + UTF-8 字节”，长度仅计后续字节，不含 BOM、终止符和自身。字符串为“转向”，两个字各占 UTF-8 的 3 字节。此字段应占多少字节？这只是题设自定义布局。',
        ('8 字节，长度值写 6', '编码数据为 2×3=6 字节，加 2 字节前缀共 8。'),
        [('4 字节，长度值写 2', '这是把 Unicode 字符数当 UTF-8 字节数。'), ('6 字节，长度值写 6', '遗漏了题设的 2 字节长度前缀。'), ('10 字节，长度值写 8', '题设明确不含 BOM/终止符且长度不含自身，没有额外 2 字节。')],
        '序列化必须服从具体字段布局，先编码再按约定计算长度。此教学格式不是宣称 AUTOSAR 的所有字符串都使用 2 字节前缀。',
        '接口描述与代码生成配置是负载解析的依据，中文输入可暴露把字符数误当字节数的错误。',
        ['序列化字节长度', '显式接口布局'], ['字符数和字节数混淆', '把教学字段布局当全局规范'], ['someip'], ['SOME/IP'],
        check=numeric({'characters':2,'utf8PerCharacter':3,'prefix':2}, 'characters * utf8PerCharacter + prefix', 8, '题设明确各字符编码长度；另有长度字段值 2×3=6。'))

    multi(ch, 'TP 重组状态与明确的接收策略',
        '教学接收器的安全策略规定：同一未完成 TP 消息内，完全相同的重复段可忽略；内容矛盾的重叠段使整条消息作废，未完成组在 1 秒后释放。哪些实现做法与协议结构及该项目策略相符？',
        [('把 Message ID、Request ID 和通信端点等作为重组上下文，防止不同消息混入', True, '不能仅凭偏移相同就认为属于同一消息。'),
         ('用 Offset、段数据长度和 More 标志维护已覆盖范围及最终边界', True, '这些信息决定空洞和完成条件。'),
         ('遇到矛盾重叠时按项目策略丢弃该重组组，并记录原因', True, '这是题设明确的安全策略，不应偷偷覆盖旧数据。'),
         ('只要收到 More=0 的段就立即交付，即便前面仍有空洞', False, '最后段的到达不能证明此前所有区间已收到。')],
        'TP 首部提供重组信息，但完整性仍需由区间覆盖验证。矛盾重叠和 1 秒资源期限是本题显式项目策略，不能泛化成所有实现的固定规则。',
        '接收器异常测试应组合乱序、重复、矛盾重叠和超时，而不只测试按序分段。',
        ['TP 完成条件', '重组资源策略'], ['末段到达即完成', '把项目异常策略当规范常数'], ['someip'], ['SOME/IP-TP'])
    multi(ch, 'SD Option Run 越界处理',
        '一个 SD 包只有 4 个 Options（索引 0～3），某条目却引用 Index1=3、Number1=2。哪些处理有依据？',
        [('在读取第二个选项前发现引用超出数组边界', True, '3 开始取 2 项需要索引 3 和 4，后者不存在。'),
         ('按照实现的无效条目/无效报文策略拒绝该无效关联，并记录越界证据', True, '应有明确验证失败处理，不能继续把未知内存当端点。'),
         ('直接把不存在的索引 4 当作“默认端点”继续调用', False, '规范的索引语义没有赋予越界项这种默认值。'),
         ('不仅检查每个 Option 的长度，还检查条目引用范围', True, '选项自身结构合法不代表对它们的引用合法。')],
        '解析器需要同时验证容器、元素和交叉引用。有效选项数组可能仍被无效条目引用；具体丢弃粒度应服从实现的规范处理。',
        '测试语料应覆盖“元素正常但关联错误”，防止将其他服务端点误绑定给当前实例。',
        ['SD 交叉引用边界', '无效输入处理'], ['越界索引回落到默认端点', '只校验独立 Option 不校验关联'], ['sd'], ['SD'])
    multi(ch, '相同头部不能证明负载兼容',
        '服务端新版本把某方法结果从 uint16 改为 uint32，客户端仍按旧部署模型解析。抓包中的 Service ID、Method ID、Protocol Version 都相同。哪些诊断结论和动作合理？',
        [('核对双方接口版本、部署模型及字段宽度，而不只比对 Message ID', True, '负载布局来自接口契约，Message ID 相同不自动代表模型一致。'),
         ('用实际返回长度和已发布接口描述交叉验证反序列化错误', True, '字段宽度变更通常能从长度和布局证据定位。'),
         ('Protocol Version 相同就代表所有应用字段保持二进制兼容', False, '协议版本与应用接口版本有不同职责。'),
         ('按项目兼容策略修正版本发布或同步部署，而非只在解析器中盲目补零', True, '应恢复明确契约，避免掩盖真实接口不兼容。')],
        '协议首部有效与应用布局兼容是不同检查。字段宽度变化要按接口版本和部署策略处理，不能依靠“头部看起来一样”跳过验证。',
        '域控制器与传感器分批升级时，部署描述版本不一致可能导致结构合法但数值整体错位。',
        ['接口部署兼容', '反序列化诊断'], ['协议版本代替接口契约', '通过补零掩盖字段错位'], ['someip'], ['SOME/IP'])
    multi(ch, '超时旧响应的隔离',
        '项目允许客户端本地超时后发起新调用，但服务端可能仍处理旧请求。为避免迟到响应被误当新结果，哪些设计有帮助？',
        [('将响应与端点、Message ID、Request ID 以及未决状态共同核对', True, '响应必须匹配仍被接受的完整调用上下文。'),
         ('明确超时后 ID 再利用策略或隔离窗口，并记录迟到响应', True, '若立即复用完整相关键，旧响应可能与新调用不可区分。'),
         ('只要本地计时器到期，就假定服务端已撤销旧操作且不可能再发送结果', False, '本地等待结束不是远端撤销确认。'),
         ('若需取消远端操作，使用接口定义的取消语义并验证结果', True, '通用本地超时不能凭空提供业务取消功能。')],
        '请求超时是本地状态转换，不自动终止远端执行。ID 生命周期和迟到结果策略必须与并发、重试和取消设计一致。',
        '控制执行器的方法可能具有副作用，盲目重试或接收迟到结果会造成状态误判。',
        ['迟到响应隔离', '调用生命周期'], ['本地超时等于远端取消', '立即复用完整关联键'], ['someip'], ['SOME/IP'])
    multi(ch, '两个客户端使用相同 Session ID',
        '两个不同客户端 A、B 调用同一服务方法，二者 Session ID 都为 1，但 Client ID 不同，返回端点也不同。哪些说法合理？',
        [('Session ID 数值相同本身不表示两次请求的 Request ID 相同', True, 'Request ID 还包含 Client ID。'),
         ('服务端相关表应保留客户端与端点上下文，不能只以 Session ID 为全局键', True, '单字段键会把不同客户端的合法调用混在一起。'),
         ('必须拒绝 B，因为 Session ID=1 已被全车任意客户端使用', False, '题设没有全车共享这一 Session ID 命名空间的依据。'),
         ('抓包关联应同时核对 Client ID 和 Session ID，并结合实际通信方向', True, '联合字段与方向才能正确对应客户端调用。')],
        '“每条调用可区分”不等于某个子字段必须全网唯一。应按协议定义的 Request ID 与通信上下文建立关联域。',
        '多诊断或测试进程同时连接时，仅按 Session ID 打日志会产生看似“响应串线”的伪故障。',
        ['Request ID 关联域', '多客户端并发'], ['Session ID 当全车唯一号', '日志丢弃 Client ID'], ['someip'], ['SOME/IP'])
    multi(ch, '控制平面与事件契约的联合定位',
        '教学接口规定：事件只在数值变化时发送，不提供固定周期心跳。客户端已订阅成功，服务器读值一直未变，事件链路计数也无新增。哪些处理合理？',
        [('先按接口契约判断静默是否符合“变化触发”条件', True, '无变化且无周期承诺时，不发送新事件可符合契约。'),
         ('用受控输入制造一次变化，并在事件产生点和接收端同时观察', True, '这能验证从事件触发到实际传输的完整路径。'),
         ('将每一次周期 Offer 都视为必须配套发送一次业务事件的标准触发', False, 'Offer 刷新发现状态，不普遍定义业务事件触发时刻。'),
         ('若业务需要失联检测，在接口或系统设计中明确心跳/新鲜度机制', True, '变化事件的静默与连接存活需有明确区分机制。')],
        '发现消息、订阅状态与业务事件触发来自不同契约。题设的变化触发策略需要通过可控变化验证，不能凭静默直接归因于网络。',
        '低变化量传感信号若没有心跳，客户端应把新鲜度要求写进接口，而不是把 Offer 当数值更新。',
        ['事件触发契约', '可控故障定位'], ['Offer 周期等于业务事件周期', '静默直接认定网络丢包'], ['someip', 'sd'], ['SOME/IP', 'SD'])

    boolean(ch, 'TP 最后一段无需 16 字节对齐',
        'SOME/IP-TP 接收器看到 More Segments=0，且该段数据长 13 字节。若其他长度和重组范围均合法，仅凭“13 不是 16 的倍数”不能判定该最后段非法。', True,
        'R21-11 要求非最后段的数据长度为 16 的倍数；最后段可承载剩余不足 16 的数据。偏移单位与末段长度约束不能混为一谈。',
        '重组器若对末段也强制整块长度，会把大量正常非整倍数业务消息拒收。',
        ['TP 末段边界', '对齐规则适用范围'], ['对最后段套用非末段长度约束'], ['someip'], ['SOME/IP-TP'])
    boolean(ch, '有效头部不替代接口模型',
        '只要 SOME/IP 固定首部和 Length 合法，客户端就可以在没有接口描述的情况下，按固定的大端 uint32 顺序可靠解出所有业务负载字段。', False,
        '首部不声明所有负载字段的完整类型、数组、联合、对齐或应用语义。必须按对应接口和部署配置解释业务负载。',
        '通用抓包工具可以先展示原始负载，但要显示可靠业务字段仍需正确的服务模型。',
        ['负载模型依赖', '协议首部边界'], ['把首部合法当业务格式已知'], ['someip'], ['SOME/IP'])
    boolean(ch, 'SD 零长度 Option Run 的接收兼容',
        '按 AUTOSAR SOME/IP-SD R22-11，一个 Option Run 的 Number=0 时，接收端应接受并处理“该 run 的 Index 非 0”的输入，且不因这个空 run 去读取该索引对应的 Option。', True,
        'R22-11 要求发送端为空 run 设置 Index=0，同时要求接收端接受 Number=0 而 Index 非 0 的情况。空 run 引用数量仍为 0。',
        '实现中区分发送侧规范化要求与接收侧兼容要求，可避免对合法需兼容输入过度拒绝。',
        ['SD 空 Option Run', '收发要求区别'], ['把发送侧 Index=0 要求直接变为接收侧拒绝条件'], ['sd'], ['SD'])
    boolean(ch, 'TP 标志不改变业务关联责任',
        '对收到的所有 SOME/IP 消息，只要 Message Type 的 TP 标志被置位，便应跳过服务和方法配置检查，自动为该 Message ID 建立无限期的重组缓冲区。', False,
        'TP 只对配置为支持分段的消息使用。接收端仍需验证消息上下文、长度和资源限制；TP 位不能绕过部署或生命周期约束。',
        '对外部输入无限建组会耗尽内存，TP 接收功能需与服务配置和资源预算共同管理。',
        ['TP 部署条件', '重组资源管理'], ['TP 位直接授权任意重组', '未完成消息无限保留'], ['someip'], ['SOME/IP-TP'])


if __name__ == '__main__':
    chapter08()
    chapter09()
    # Other chapter authoring functions are called below when this script is complete.
    output = ROOT / 'staging' / 'r03-network-diagnostics.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps({'version':'1.2.0','questions':QUESTIONS}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (output.parent / 'r03-network-diagnostics-checks.json').write_text(json.dumps({'checks':CHECKS}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(COUNTERS, 'checks', len(CHECKS))
