"""
多Agent协作智能法律合同审查系统 - 原型框架
模拟：甲方Agent、乙方Agent、合规Agent、首席审查Agent
通过多轮对抗辩论定位合同风险，生成带修改建议的批注稿
"""
import random
from typing import List, Dict, Tuple

# ------------------- 模拟合同条款数据 -------------------
# 真实场景中，这些条款会从上传的合同文件中提取
SAMPLE_CONTRACT = [
    {"id": 1, "title": "违约金条款", "content": "若甲方逾期付款，每日按未付款项的0.5%支付违约金。"},
    {"id": 2, "title": "知识产权归属", "content": "合作期间产生的所有知识产权均归乙方所有。"},
    {"id": 3, "title": "保密条款", "content": "双方对合作中获知的商业秘密永久保密。"},
    {"id": 4, "title": "争议解决", "content": "发生争议由乙方所在地法院管辖。"},
    {"id": 5, "title": "交付验收", "content": "乙方交付后甲方须在3日内验收，逾期视为验收合格。"}
]

# ------------------- 模拟法规知识库 -------------------
# 实际系统可接入法律法规API或向量数据库
LEGAL_KNOWLEDGE = {
    "违约金上限": "违约金过高可能被法院调减。根据《民法典》第585条，违约金超过实际损失30%的部分不予支持。",
    "知识产权公平": "显失公平的知识产权归属条款可依据《民法典》第151条申请撤销。",
    "保密期限": "保密期限应当合理，永久保密在未采取脱密措施的情况下可能被认定无效。",
    "管辖法院": "约定管辖不得违反级别管辖和专属管辖，且需考虑双方诉讼便利性。",
    "验收期限": "验收期过短可能被认定为加重对方责任，从而影响条款效力。"
}

# ------------------- Agent基类 -------------------
class BaseAgent:
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role

    def analyze(self, clause: Dict) -> Dict:
        """分析单个条款，返回风险标注"""
        raise NotImplementedError

# ------------------- 甲方立场Agent -------------------
class PartyAAgent(BaseAgent):
    def __init__(self):
        super().__init__("甲方立场Agent", "保护甲方利益")

    def analyze(self, clause: Dict) -> Dict:
        risks = []
        # 模拟甲方视角的风险识别
        if clause["id"] == 1:
            risks.append("违约金比例0.5%/日过高，年化达182.5%，存在被调减风险，且对甲方财务压力极大")
        if clause["id"] == 2:
            risks.append("知识产权全部归乙方，甲方丧失共同研发成果的使用权，极不公平")
        if clause["id"] == 4:
            risks.append("乙方所在地法院管辖增加甲方诉讼成本，应争取甲方所在地或中立地区")
        if clause["id"] == 5:
            risks.append("3日验收期过短，甲方难以完成充分测试，逾期视为合格显失公平")
        return {"clause_id": clause["id"], "agent": self.name, "risks": risks, "severity": "高" if risks else "无"}

# ------------------- 乙方立场Agent -------------------
class PartyBAgent(BaseAgent):
    def __init__(self):
        super().__init__("乙方立场Agent", "维护乙方商业合理性")

    def analyze(self, clause: Dict) -> Dict:
        defenses = []
        # 模拟乙方对这些条款的辩护
        if clause["id"] == 1:
            defenses.append("违约金是履约保证的必要手段，0.5%是行业常见标准，且仅在逾期时触发")
        if clause["id"] == 2:
            defenses.append("乙方投入核心技术和人员，产出应归乙方，可给予甲方免费永久使用许可作为折中")
        if clause["id"] == 4:
            defenses.append("乙方为服务提供方，所在地管辖便于事实核查，是交易习惯")
        if clause["id"] == 5:
            defenses.append("项目为标准化交付，3日验收可满足一般检测需求，避免无限期拖延")
        return {"clause_id": clause["id"], "agent": self.name, "defenses": defenses, "position": "维持原条款"}

# ------------------- 合规审查Agent -------------------
class ComplianceAgent(BaseAgent):
    def __init__(self):
        super().__init__("合规审查Agent", "法律合规性验证")

    def analyze(self, clause: Dict) -> Dict:
        violations = []
        legal_basis = []
        if clause["id"] == 1:
            violations.append("违约金可能超过法定上限")
            legal_basis.append(LEGAL_KNOWLEDGE["违约金上限"])
        if clause["id"] == 3:
            violations.append("永久保密期限缺乏合理性")
            legal_basis.append(LEGAL_KNOWLEDGE["保密期限"])
        if clause["id"] == 4:
            violations.append("管辖约定可能增加相对方诉累")
            legal_basis.append(LEGAL_KNOWLEDGE["管辖法院"])
        return {"clause_id": clause["id"], "agent": self.name, "violations": violations, "legal_basis": legal_basis}

# ------------------- 首席审查Agent（辩论协调与报告生成） -------------------
class ChiefReviewAgent:
    def __init__(self):
        self.agents = {
            "甲方": PartyAAgent(),
            "乙方": PartyBAgent(),
            "合规": ComplianceAgent()
        }

    def debate(self, clause: Dict) -> Dict:
        """多Agent对抗辩论：甲方提出风险，乙方防御，合规居中裁决"""
        a_result = self.agents["甲方"].analyze(clause)
        b_result = self.agents["乙方"].analyze(clause)
        c_result = self.agents["合规"].analyze(clause)

        # 模拟辩论博弈：结合多方意见得出最终建议
        final_risk = "低"
        suggestion = []
        debate_log = []

        if a_result["risks"]:
            debate_log.append(f"[甲方] {a_result['risks'][0]}")
        if b_result["defenses"]:
            debate_log.append(f"[乙方] {b_result['defenses'][0]}")
        if c_result["violations"]:
            debate_log.append(f"[合规] 法律依据: {c_result['legal_basis'][0][:30]}...")
            final_risk = "高"

        # 首席根据对抗结果生成修改建议
        if clause["id"] == 1:
            suggestion.append("建议将违约金调降至每日0.05%-0.1%，并设置上限（如不超过合同总额的10%）")
        elif clause["id"] == 2:
            suggestion.append("建议修改为：合作期间产生的知识产权双方共有，任何一方对外许可需经对方书面同意")
        elif clause["id"] == 3:
            suggestion.append("保密期限改为合同终止后5年或采取脱密措施后终止")
        elif clause["id"] == 4:
            suggestion.append("管辖改为甲方所在地或合同签订地人民法院")
        elif clause["id"] == 5:
            suggestion.append("验收期延长至15个工作日，逾期需二次书面催告后方可视为合格")

        return {
            "clause_id": clause["id"],
            "title": clause["title"],
            "risk_level": final_risk,
            "debate_log": debate_log,
            "suggestion": suggestion,
            "agents_involved": ["甲方", "乙方", "合规"]
        }

    def review_contract(self, contract: List[Dict]) -> Dict:
        """完整审查流程：遍历条款，启动辩论，输出最终报告"""
        results = []
        for clause in contract:
            result = self.debate(clause)
            results.append(result)

        # 统计风险等级
        high_risk_count = sum(1 for r in results if r["risk_level"] == "高")
        return {
            "contract_summary": f"共审查{len(contract)}项条款，发现{high_risk_count}项高风险条款",
            "clause_reviews": results,
            "overall_advice": "建议在签署前针对高风险条款进行修改谈判" if high_risk_count > 0 else "合同不存在重大风险"
        }

# ------------------- 运行演示 -------------------
if __name__ == "__main__":
    chief = ChiefReviewAgent()
    report = chief.review_contract(SAMPLE_CONTRACT)

    print("=" * 50)
    print("智能法律合同审查报告")
    print("=" * 50)
    print(report["contract_summary"])
    print("-" * 50)

    for review in report["clause_reviews"]:
        print(f"\n【条款{review['clause_id']}】{review['title']}")
        print(f"风险等级: {review['risk_level']}")
        print("辩论记录:")
        for log in review["debate_log"]:
            print(f"  {log}")
        print("修改建议:")
        for sug in review["suggestion"]:
            print(f"  ◆ {sug}")

    print("\n" + "=" * 50)
    print("总体建议:", report["overall_advice"])