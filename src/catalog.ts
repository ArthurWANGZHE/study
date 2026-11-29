import { type Question } from './models';
import editableBank from '../question_bank.json';
import { parseEditableBank,isActiveQuestion } from './editableBank';
export const chapters=[
 ['整车与电子电气架构','Automotive E/E Architecture',100,[]],['半导体与计算平台','Semiconductor & Computing',150,[1]],['硬件与电子电路','Hardware & Circuits',200,[2]],['电源与状态管理','Power & State Management',200,[3]],['嵌入式软件架构','Embedded Software',200,[2]],['通信基础','Communication Fundamentals',150,[1]],['CAN / CAN FD / LIN','CAN Networks',250,[6]],['车载以太网','Automotive Ethernet',250,[6]],['中间件与 SOME/IP','Middleware & SOME/IP',180,[8]],['AUTOSAR 架构','Classic & Adaptive',180,[5,7,8]],['网络管理','Network Management',120,[4,10]],['UDS 诊断','UDS Diagnostics',250,[6,7]],['DoCAN / ISO-TP / DoIP','Diagnostic Transport',180,[8,12]],['刷写与 OTA','Flashing & OTA',180,[5,12,13]],['故障与热管理','Fault & Thermal',150,[3,4]],['功能安全','Functional Safety',150,[2,15]],['汽车网络安全','Cybersecurity',120,[5,8]],['系统工程与需求','Systems & Requirements',150,[1]],['ASPICE 与开发流程','Automotive SPICE',120,[18]],['系统集成与测试','Integration & Debugging',220,[7,8,12,18]]
].map((c,i)=>({id:`ch${String(i+1).padStart(2,'0')}`,number:i+1,title:c[0] as string,en:c[1] as string,target:c[2] as number,prerequisites:(c[3] as number[]).map(n=>`ch${String(n).padStart(2,'0')}`)}));
export const builtInQuestions=parseEditableBank(editableBank).questions;
export const chapterName=(id:string)=>chapters.find(c=>c.id===id)?.title??id;
export function activeCatalog(base:Question[]=builtInQuestions){return base.filter(isActiveQuestion);}
