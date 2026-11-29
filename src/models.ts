import { z } from 'zod';
export const types = {single:'单选题',multiple:'多选题',boolean:'判断题',fill:'填空题',calculation:'计算题',code:'源码阅读',can:'CAN 报文',ethernet:'网络报文',scenario:'工程场景',troubleshooting:'故障分析',requirement:'需求评审',short:'简答题'};
export const questionSchema = z.object({
 id:z.string().min(1),chapterId:z.string().regex(/^ch(0[1-9]|1[0-9]|20)$/),subchapterId:z.string().min(1),knowledgePointIds:z.array(z.string()).min(1),
 type:z.enum(['single','multiple','boolean','fill','calculation','code','can','ethernet','scenario','troubleshooting','requirement','short']),difficulty:z.number().int().min(1).max(5),
 title:z.string().min(1),question:z.string().min(1),options:z.array(z.object({id:z.string().min(1),text:z.string().min(1)})),correctAnswers:z.array(z.string().min(1)).min(1),
 explanation:z.string().min(1),optionExplanations:z.record(z.string()),engineeringContext:z.string().min(1),commonMistakes:z.array(z.string()),
 terminology:z.array(z.object({term:z.string(),fullName:z.string(),definition:z.string()})),references:z.array(z.object({title:z.string(),url:z.string().url()})),
 relatedQuestionIds:z.array(z.string()),tags:z.array(z.string()),estimatedTime:z.number().positive(),version:z.string(),verificationStatus:z.enum(['verified','needs_review']),
 codeBlock:z.string().optional(),language:z.string().optional(),diagram:z.string().optional(),traceData:z.union([z.string(),z.array(z.unknown()),z.record(z.unknown())]).optional(),packetData:z.union([z.string(),z.array(z.unknown()),z.record(z.unknown())]).optional(),calculationFormula:z.string().optional(),numericAnswer:z.number().optional(),tolerance:z.number().nonnegative().optional(),scoringRubric:z.array(z.string()).optional()
}).superRefine((q,ctx)=>{
 const ids=q.options.map(o=>o.id);
 if(new Set(q.correctAnswers).size!==q.correctAnswers.length)ctx.addIssue({code:'custom',message:'正确答案不能重复'});
 if(q.verificationStatus==='verified'&&!q.references.length)ctx.addIssue({code:'custom',message:'已审核题目至少需要一项参考来源；自编草稿请使用 needs_review'});
 if(!q.subchapterId.startsWith(q.chapterId+'-'))ctx.addIssue({code:'custom',message:'二级章节不属于指定章节'});
 if(new Set(ids).size!==ids.length)ctx.addIssue({code:'custom',message:'重复选项 ID'});
 if(q.options.length && q.correctAnswers.some(a=>!ids.includes(a)))ctx.addIssue({code:'custom',message:'答案不在选项中'});
 if(q.options.some(o=>!q.optionExplanations[o.id]))ctx.addIssue({code:'custom',message:'缺少选项解释'});
 if(q.type==='multiple'&&q.correctAnswers.length<2)ctx.addIssue({code:'custom',message:'多选题需至少两个答案'});
 if(q.type==='calculation'&&q.numericAnswer===undefined)ctx.addIssue({code:'custom',message:'计算题需 numericAnswer'});
 if(!q.options.length&&!['fill','calculation'].includes(q.type)&&!q.scoringRubric?.length)ctx.addIssue({code:'custom',message:'简答题需评分点'});
});
export type Question=z.infer<typeof questionSchema>;
export type Attempt={id:string;questionId:string;answers:string[];correct:boolean;at:number;seconds:number;mode:'practice'|'exam'|'self';reason:string;updatedAt?:number};
export type Review={questionId:string;firstWrong:number;lastWrong:number;errors:number;streak:number;due:number;mastered:boolean;manual?:{value:boolean;updatedAt:number;basedOn:string}};
export type Note={questionId:string;favorite:boolean;text:string;flag:string;fieldTimes?:Partial<Record<'favorite'|'text'|'flag',number>>};
export type Exam={id:string;title:string;questionIds:string[];answers:Record<string,string[]>;selfScores:Record<string,boolean>;started:number;deadline:number;finished?:number;committed?:boolean;snapshot?:Question[];updatedAt?:number;answerTimes?:Record<string,number>;scoreTimes?:Record<string,number>};
export type Study={id:string;at:number;seconds:number;chapterId:string};
