"""Sinh file extract/content/fill_blank_seeds.json từ bài tập điền vào chỗ trống
trong 2 giáo trình gốc (data/raw/lesson_{1,6,7,8}.json) kết hợp đáp án chuẩn
từ tài liệu Ôn Tập Bài 6, 7, 8.
Chạy: py extract/build_fill_blank_seeds.py
"""
import json
import os
import re
import sys
import unicodedata

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT, "extract", "content", "fill_blank_seeds.json")


def nfc(s):
    return unicodedata.normalize("NFC", str(s or "")).strip()


def clean_sentence(raw: str) -> str:
    s = re.sub(r"^\d+\.\s*", "", nfc(raw))
    # Bỏ phần lựa chọn A. ... B. ... C. ... ở cuối câu (nếu có)
    s = re.sub(r"\s+A\..*$", "", s).strip()
    # Chuẩn hoá chỗ trống thành （ ）
    s = re.sub(r"[（(]\s*[）)]", "（ ）", s)
    return s


def load_ex(lesson: int, ex_idx: int):
    with open(os.path.join(ROOT, "data", "raw", f"lesson_{lesson}.json"), encoding="utf-8") as f:
        d = json.load(f)
    return d["exercises"][ex_idx]


def make_item(lesson, page, sentence, answer, distractors, explanation, source="pdf", needs_review=False):
    sent = clean_sentence(sentence)
    assert sent.count("（ ）") == 1, f"L{lesson} phải có đúng 1 chỗ trống: {sent}"
    ans = nfc(answer)
    dists = [nfc(x) for x in distractors if nfc(x) != ans]
    assert len(dists) == 3 and len(set(dists)) == 3, f"L{lesson} distractors lỗi ({ans}): {dists}"
    return {
        "lesson": lesson,
        "page": page,
        "source": source,
        "needs_review": needs_review,
        "sentence": sent,
        "answer": ans,
        "distractors": dists,
        "explanation": nfc(explanation),
    }


def main():
    items = []

    # =========================================================================
    # BÀI 1 — Han ngu Boya CC1 (1).pdf (tr. 15–16)
    # =========================================================================
    l1_ex5 = load_ex(1, 5)["items"]  # 选词填空 1: 盯 凑 撅 皱 引 投 抹 咽 甩 待
    l1_ex5_spec = [
        ("皱", ["盯", "撅", "甩"], "「皱眉头」(zhòu méitóu) — nhíu mày."),
        ("撅", ["皱", "抹", "咽"], "「撅着嘴」(juē zhe zuǐ) — bĩu môi, tỏ vẻ không vui."),
        ("凑", ["投", "引", "待"], "「凑近」(còu jìn) — ghé sát lại gần tai để nói nhỏ."),
        ("引", ["凑", "投", "盯"], "「引得大家笑了起来」(yǐn) — khiến/làm cho mọi người bật cười."),
        ("抹", ["甩", "咽", "撅"], "「把嘴一抹」(mǒ) — quệt/lau miệng một cái rồi đi luôn."),
        ("咽", ["抹", "甩", "盯"], "「咽不下去」(yàn) — thuốc đắng quá không nuốt trôi được."),
        ("盯", ["凑", "投", "皱"], "「盯着照片」(dīng) — nhìn chằm chằm vào bức ảnh trên tường."),
        ("甩", ["抹", "撅", "凑"], "「一甩头」(shuǎi) — hất đầu quay đi vì giận/gấp."),
        ("待", ["引", "投", "盯"], "「平等待人」(dài rén) — đối xử bình đẳng với mọi người."),
        ("投", ["凑", "引", "待"], "「把目光投到……身上」(tóu) — hướng/dồn ánh mắt về phía tên trộm."),
    ]
    for raw, (ans, dists, exp) in zip(l1_ex5, l1_ex5_spec):
        items.append(make_item(1, 15, raw, ans, dists, exp))

    l1_ex6 = load_ex(1, 6)["items"]  # 选词填空 2: 深邃 深刻 提示 提醒 得意 满意 忧愁 忧郁 嘲笑 讥笑
    l1_ex6_spec = [
        ("满意", ["得意", "忧愁", "深邃"], "「很满意」(mǎnyì) — hài lòng; ông chủ không hài lòng vì tiết lộ chuyện công ty."),
        ("提示", ["提醒", "嘲笑", "得意"], "「提示一下」(tíshì) — gợi ý khi nghĩ mãi không ra."),
        ("得意", ["满意", "忧郁", "深刻"], "「别得意得太早」(déyì) — đừng đắc ý/tự mãn quá sớm khi trận đấu chưa kết thúc."),
        ("深邃", ["深刻", "忧郁", "得意"], "「目光深邃」(shēnsuì) — ánh mắt sâu thẳm, toát vẻ trí tuệ."),
        ("深刻", ["深邃", "满意", "忧愁"], "「问题提得很深刻」(shēnkè) — đặt vấn đề rất sâu sắc."),
        ("嘲笑", ["提醒", "提示", "得意"], "「嘲笑自己」(cháoxiào) — tự giễu cợt/chế giễu trí nhớ của bản thân (có thể dùng tự trào)."),
        ("忧愁", ["忧郁", "满意", "得意"], "「人人很忧愁」(yōuchóu) — lo lắng, sầu muộn vì việc làm ăn sa sút."),
        ("忧郁", ["忧愁", "深邃", "深刻"], "「性格忧郁」(yōuyù) — tính cách u uất, trầm buồn (thường đi với 性格)."),
        ("讥笑", ["提醒", "提示", "满意"], "「讥笑她」(jīxiào) — chế nhạo, mỉa mai đầy ác ý khiến cô tức giận."),
        ("提醒", ["提示", "嘲笑", "讥笑"], "「提醒不要超速」(tíxǐng) — nhắc nhở để tránh mắc lỗi/nguy hiểm trên cao tốc."),
    ]
    for raw, (ans, dists, exp) in zip(l1_ex6, l1_ex6_spec):
        items.append(make_item(1, 15, raw, ans, dists, exp))

    l1_ex8 = load_ex(1, 8)["items"]  # 八、选择正确的答案
    l1_ex8_spec = [
        ("眯眯", ["哈哈", "嘻嘻", "呵呵"], "「笑眯眯」(xiàomīmī) — cười híp mắt, miêu tả ánh mắt hiền hậu."),
        ("直到", ["到", "一直", "甚至"], "「直到……才/也」(zhídào) — cho đến khi tôi đắc ý reo lên."),
        ("启发", ["开发", "打发", "发现"], "「启发他们」(qǐfā) — gợi mở, khai sáng cho các bạn nhỏ đoán câu đố."),
        ("不行", ["不能", "不了", "不得"], "「委屈得不行」(bùxíng) — cấu trúc 「Adj + 得不行」 biểu thị mức độ cực kỳ (tủi thân không chịu nổi)."),
        ("又", ["反", "再", "还"], "「很喜欢，又不肯说」(yòu) — lại (biểu thị hai tình huống tồn tại song song mang tính trái ngược nhẹ)."),
        ("中", ["来", "会", "出"], "「猜不中」(cāi bù zhòng) — đoán không trúng."),
        ("尽", ["到", "完", "透"], "「想尽办法」(xiǎng jìn bànfǎ) — cụm cố định: nghĩ hết mọi cách."),
    ]
    for raw, (ans, dists, exp) in zip(l1_ex8, l1_ex8_spec):
        items.append(make_item(1, 16, raw, ans, dists, exp))

    # =========================================================================
    # BÀI 6 — Han ngu Boya CC1.pdf (tr. 119–120) + Ôn tập (tr. 9–10)
    # =========================================================================
    l6_ex6 = load_ex(6, 6)["items"]  # 七、选词填空
    l6_ex6_spec = [
        ("奇怪", ["古怪", "懊恼", "犹豫"], "「奇怪」(qíguài) — kỳ lạ: bình thường hoạt bát đột nhiên ít nói, tạo cảm giác ngạc nhiên trung tính."),
        ("束缚", ["约束", "踌躇", "懊悔"], "「束缚」(shùfù) — trói buộc: đi với 「旧的观念」(quan niệm cũ) + 「手脚」."),
        ("犹豫", ["古怪", "束缚", "懊恼"], "「犹豫不决」(yóuyù bù jué) — do dự không quyết định được (chú ý: không đặt 踌躇 làm nhiễu vì 踌躇不决 cũng đúng)."),
        ("懊悔", ["懊恼", "奇怪", "犹豫"], "「懊悔」(àohuǐ) — hối hận, ăn năn vì đã bỏ lỡ cơ hội du học."),
        ("奇怪", ["束缚", "懊悔", "踌躇"], "「表情有些奇怪」(qíguài) — biểu cảm có chút khác thường (không đặt 古怪 làm nhiễu vì sách ôn tập chấp nhận cả hai)."),
        ("犹豫", ["约束", "懊恼", "古怪"], "「犹豫着拿不定主意」(yóuyù) — lưỡng lự, dùng tự nhiên trong khẩu ngữ 「真让人着急」."),
        ("踌躇", ["犹豫", "古怪", "懊悔"], "「踌躇满志」(chóuchú mǎnzhì) — thành ngữ cố định: đắc ý, mãn nguyện khi đạt được học vị tiến sĩ."),
        ("束缚", ["约束", "奇怪", "懊恼"], "「束缚起来」(shùfù) — nghĩa đen: trói chặt cơ thể lại để cướp tài sản."),
        ("约束", ["束缚", "犹豫", "懊悔"], "「约束学生」(yuēshù) — ràng buộc, đi với 「规章制度」(quy chế, nội quy)."),
        ("古怪", ["奇怪", "懊恼", "束缚"], "「样子非常古怪」(gǔguài) — kỳ dị, quái đản, sắc thái tiêu cực/đáng sợ."),
        ("懊悔", ["懊恼", "奇怪", "踌躇"], "「懊悔不已」(àohuǐ bùyǐ) — vô cùng hối hận vì ngày nhỏ chế giễu bạn khuyết tật."),
        ("懊恼", ["懊悔", "古怪", "约束"], "「心里懊恼极了」(àonǎo) — bực bội, phiền muộn vì làm mất giấy tờ quan trọng."),
    ]
    for raw, (ans, dists, exp) in zip(l6_ex6, l6_ex6_spec):
        items.append(make_item(6, 119, raw, ans, dists, exp))

    l6_ex8 = load_ex(6, 8)["items"]  # 九、选择正确的答案
    l6_ex8_spec = [
        ("浓重", ["浓厚", "浓郁", "浓烈"], "「口音浓重」(nóngzhòng) — giọng địa phương nặng; 浓郁 dùng cho hương thơm, 浓厚 dùng cho hứng thú/màu sắc."),
        ("免", ["除", "废", "省"], "「就免了吧」(miǎn) — khẩu ngữ: thôi khỏi/bỏ qua đi."),
        ("尝试", ["试验", "试行", "测试"], "「尝试一下」(chángshì) — thử sức với chuyện mới mẻ; 试验 dùng cho thí nghiệm, 试行 cho chính sách."),
        ("隔绝", ["隔断", "间隔", "隔离"], "「与世隔绝」(yǔ shì géjué) — thành ngữ cố định: tách biệt với thế giới bên ngoài."),
        ("帧", ["篇", "页", "段"], "「一帧照片」(zhēn) — lượng từ dùng cho tranh ảnh, bức họa."),
        ("敏感", ["敏捷", "灵敏", "敏锐"], "「对情绪变化非常敏感」(mǐngǎn) — nhạy cảm với cảm xúc; 敏捷 cho động tác/tư duy, 灵敏 cho máy móc/khứu giác."),
        ("眼色", ["脸色", "神色", "气色"], "「使了一个眼色」(shǐ yǎnsè) — cụm cố định: nháy mắt ra hiệu."),
        ("显露", ["显示", "显得", "显现"], "「显露出来的表情」(xiǎnlù) — biểu cảm lộ rõ ra trên khuôn mặt."),
    ]
    for raw, (ans, dists, exp) in zip(l6_ex8, l6_ex8_spec):
        items.append(make_item(6, 120, raw, ans, dists, exp))

    # =========================================================================
    # BÀI 7 — Han ngu Boya CC1.pdf (tr. 140–142) + Ôn tập (tr. 20–21)
    # =========================================================================
    l7_ex6 = load_ex(7, 6)["items"]  # 六、选词填空 (2)
    l7_ex6_spec = [
        ("过程", ["历程", "摸索", "屈服"], "「互相了解的过程」(guòchéng) — quá trình của sự việc thông thường, ngắn hạn."),
        ("险峻", ["险恶", "探索", "服从"], "「险峻的高山」(xiǎnjùn) — núi cao và dốc hiểm trở, đối lập với đồng cỏ bằng phẳng."),
        ("服从", ["屈服", "探索", "过程"], "「服从指挥」(fúcóng) — phục tùng mệnh lệnh/chỉ huy, mang trực tiếp tân ngữ."),
        ("摸索", ["探索", "历程", "险峻"], "「经过许多年的摸索」(mōsuǒ) — tự mày mò tìm tòi nhiều năm mới đúc kết được kinh nghiệm."),
        ("探索", ["摸索", "服从", "险恶"], "「探索大千世界的奥秘」(tànsuǒ) — khám phá bí ẩn sâu xa của thế giới."),
        ("历程", ["过程", "险峻", "摸索"], "「艰苦的战斗历程」(lìchéng) — chặng đường lịch sử dài, gian khổ và phi thường đã trải qua."),
        ("屈服", ["服从", "险恶", "历程"], "「屈服于外界的压力」(qūfú) — cúi đầu khuất phục trước áp lực (dùng cấu trúc 屈服于)."),
        ("险恶", ["险峻", "屈服", "过程"], "「处境十分险恶」(xiǎn'è) — hoàn cảnh/tình thế cực kỳ nguy hiểm."),
    ]
    for raw, (ans, dists, exp) in zip(l7_ex6, l7_ex6_spec):
        items.append(make_item(7, 140, raw, ans, dists, exp))

    l7_ex8 = load_ex(7, 8)["items"]  # 八、选择正确的答案
    l7_ex8_spec = [
        ("怀", ["有", "找", "带"], "「怀着不同的目的」(huái) — mang trong lòng những mục đích khác nhau."),
        ("更", ["还", "越", "再"], "「行一步盼一步更艰难一步」(gèng) — càng thêm gian nan hơn một bước."),
        ("啼", ["叮", "咬", "喊"], "「猿啼狼啸」(yuán tí láng xiào) — vượn hú sói tru."),
        ("屈服", ["克服", "征服", "服从"], "「没有害怕屈服」(qūfú) — không hề sợ hãi hay khuất phục."),
        ("迈", ["走", "奔", "跨"], "「迈着匆匆的脚步」(mài) — sải những bước chân vội vã."),
        ("温暖", ["温和", "和气", "暖和"], "「温暖的渔村」(wēnnuǎn) — làng chài ấm áp (nguyên văn bài khóa)."),
        ("皑皑", ["苍苍", "蒙蒙", "茫茫"], "「皑皑的雪山」(ái'ái) — núi tuyết trắng xóa."),
        ("黯淡", ["黑暗", "发黑", "灰暗"], "「眼神黯淡无光」(àndàn) — ánh mắt tối sầm vô hồn."),
        ("下", ["起", "住", "出"], "「刻下沧桑」(kè xià) — khắc xuống dấu vết tang thương của năm tháng."),
        ("毕竟", ["究竟", "到底", "终于"], "「毕竟」(bìjìng) — suy cho cùng, nhấn mạnh sự thật hiển nhiên (究竟/到底 thường dùng trong câu hỏi)."),
        ("整整", ["整个", "完整", "全部"], "「整整二十年」(zhěngzhěng) — tròn hai mươi năm, bổ nghĩa cho số lượng thời gian."),
    ]
    for raw, (ans, dists, exp) in zip(l7_ex8, l7_ex8_spec):
        items.append(make_item(7, 141, raw, ans, dists, exp))

    l7_ex9 = load_ex(7, 9)["items"]  # 九、成语/四字格填空
    l7_ex9_spec = [
        ("面面相觑", ["吞吞吐吐", "神采奕奕", "死里逃生"], "「面面相觑」(miànmiàn xiāng qù) — nhìn nhau không nói nên lời trước tình huống khó xử."),
        ("神采奕奕", ["面黄肌瘦", "面面相觑", "披荆斩棘"], "「神采奕奕」(shéncǎi yìyì) — tinh thần phấn chấn, rạng rỡ dù đã trải qua nhiều thăng trầm."),
        ("死里逃生", ["风餐露宿", "披荆斩棘", "茹毛饮血"], "「死里逃生」(sǐ lǐ táo shēng) — thoát chết trong gang tấc khi đồng đội đều hy sinh."),
        ("披荆斩棘", ["风餐露宿", "死里逃生", "面黄肌瘦"], "「披荆斩棘」(pī jīng zhǎn jí) — chặt gai mở đường, vượt mọi chông gai để tìm nguồn sông."),
        ("吞吞吐吐", ["面面相觑", "神采奕奕", "风餐露宿"], "「吞吞吐吐」(tūntūntǔtǔ) — nói năng ấp úng, ngập ngừng không rõ ràng."),
        ("风餐露宿", ["茹毛饮血", "披荆斩棘", "死里逃生"], "「风餐露宿」(fēng cān lù sù) — ăn gió nằm sương dài ngày ngoài trời."),
        ("面黄肌瘦", ["神采奕奕", "风餐露宿", "吞吞吐吐"], "「面黄肌瘦」(miàn huáng jī shòu) — mặt vàng gầy gò, suy dinh dưỡng."),
        ("茹毛饮血", ["风餐露宿", "面黄肌瘦", "披荆斩棘"], "「茹毛饮血」(rú máo yǐn xuè) — ăn lông ở lỗ, cuộc sống thời nguyên thủy."),
    ]
    for raw, (ans, dists, exp) in zip(l7_ex9, l7_ex9_spec):
        items.append(make_item(7, 142, raw, ans, dists, exp))

    # =========================================================================
    # BÀI 8 — Han ngu Boya CC1.pdf (tr. 159–161) + Ôn tập (tr. 28–29)
    # =========================================================================
    l8_ex5 = load_ex(8, 5)["items"]  # 六、选词填空 (1)
    # Các câu đơn chỗ trống + tách rõ câu 3 (lấy chỗ trống 1) và câu 6 (lấy chỗ trống 1)
    l8_ex5_custom = [
        (l8_ex5[0], "教导", ["敬业", "用心", "安然"], "「谆谆教导」(jiàodǎo) — ân cần chỉ bảo, dạy dỗ các vận động viên trẻ."),
        (l8_ex5[1], "敬业", ["义气", "体面", "用心"], "「敬业精神」(jìngyè) — tinh thần kính nghiệp, yêu nghề."),
        ("那个学生就是今年北京市高考文科（ ）。他的全家甚至学校的老师同学都为他感到无上的光荣。",
         "状元", ["顶尖", "美誉", "谬论"], "「高考文科状元」(zhuàngyuán) — thủ khoa khối xã hội kỳ thi đại học."),
        (l8_ex5[3], "用心", ["教导", "敬业", "丝毫"], "「用心良苦」(yòngxīn liángkǔ) — dụng tâm sâu sắc, dày công suy tính."),
        (l8_ex5[4], "踪迹", ["美誉", "谬论", "体面"], "「发现老虎的踪迹」(zōngjì) — phát hiện dấu vết của hổ trong rừng."),
        ("上海的轻工业一直保持着国内（ ）水平，其产品一直在全国享有美誉。",
         "顶尖", ["无上", "安然", "丝毫"], "「顶尖水平」(dǐngjiān) — trình độ đỉnh cao, hàng đầu trong nước."),
        (l8_ex5[6], "义气", ["敬业", "体面", "美誉"], "「讲义气」(yìqì) — trọng nghĩa khí, sống vì bạn bè không màng lợi ích cá nhân."),
        (l8_ex5[7], "体面", ["美誉", "义气", "安然"], "「有失体面」(yǒu shī tǐmiàn) — làm mất thể diện khi mặc đồ rách đi dự tiệc."),
        (l8_ex5[8], "谬论", ["美誉", "踪迹", "教导"], "「驳斥……的谬论」(miùlùn) — bác bỏ luận điệu sai trái, hoang đường."),
        (l8_ex5[9], "安然", ["体面", "敬业", "无上"], "「倒很安然」(ānrán) — gãy chân mà vẫn bình thản như không."),
    ]
    for raw, ans, dists, exp in l8_ex5_custom:
        items.append(make_item(8, 159, raw, ans, dists, exp))

    l8_ex6 = load_ex(8, 6)["items"]  # 六（续）选词填空 (2)
    l8_ex6_spec = [
        ("回忆", ["回想", "完满", "相信"], "「留下痛苦的回忆」(huíyì) — làm danh từ tân ngữ sau 「留下」(回想 chỉ là động từ)."),
        ("相信", ["信任", "信赖", "回想"], "「相信他说的话全是真的」(xiāngxìn) — tin là thật, mang được mệnh đề làm tân ngữ."),
        ("完满", ["完美", "完备", "信任"], "「完满地完成了各项任务」(wánmǎn) — hoàn thành công việc trọn vẹn, viên mãn."),
        ("信任", ["相信", "完备", "回忆"], "「信任他们，像信任自己的良心」(xìnrèn) — tin tưởng giao phó cho người (không đặt 信赖 làm nhiễu vì sách ôn tập chấp nhận cả hai)."),
        ("完备", ["完美", "完满", "信赖"], "「设备还不完备」(wánbèi) — trang thiết bị/thủ tục chưa đầy đủ."),
        ("信赖", ["相信", "完美", "回想"], "「值得信赖的人」(xìnlài) — người đáng tin cậy để nương tựa/giao việc (không đặt 信任 làm nhiễu vì cả hai đều hợp)."),
        ("完美", ["完备", "完满", "回忆"], "「构图十分完美」(wánměi) — bố cục bức tranh đẹp hoàn mỹ không tì vết."),
        ("回想", ["相信", "完满", "完备"], "「回想起来」(huíxiǎng) — nhớ lại chuyện mùa hè năm ngoái (không đặt 回忆 làm nhiễu vì 回忆起来 cũng đúng)."),
    ]
    for raw, (ans, dists, exp) in zip(l8_ex6, l8_ex6_spec):
        items.append(make_item(8, 159, raw, ans, dists, exp))

    l8_ex8 = load_ex(8, 8)["items"]  # 八、选择正确的答案
    l8_ex8_spec = [
        ("任何", ["各", "所有", "每"], "「任何一个行当」(rènhé) — bất kỳ ngành nghề nào."),
        ("生", ["来", "出", "起"], "「生羡慕别人之心」(shēng) — cấu trúc văn viết 「生……之心」(nảy sinh lòng...)."),
        ("于", ["了", "为", "以"], "「满足于」(mǎnzú yú) — hài lòng với ngành nghề của mình."),
        ("拄", ["挽", "搀", "扶"], "「拄着一根杖」(zhǔ) — chống một cây gậy."),
        ("藉", ["凭", "因", "由"], "「藉……来……」(jiè) — văn viết: mượn (chuyện quạ mớm mồi) để khuyên răn chữ hiếu."),
        ("下去", ["起来", "下来", "过去"], "「独享下去」(xiàqù) — tiếp tục độc hưởng về sau."),
        ("所谓", ["所属", "所为", "所有"], "「所谓“高等教育”」(suǒwèi) — cái gọi là “giáo dục đại học”, mang hàm ý mỉa mai."),
    ]
    for raw, (ans, dists, exp) in zip(l8_ex8, l8_ex8_spec):
        items.append(make_item(8, 161, raw, ans, dists, exp))

    l8_ex9 = load_ex(8, 9)["items"]  # 九、成语填空
    l8_ex9_spec = [
        ("唉声叹气", ["无可奈何", "安分守己", "言过其实"], "「唉声叹气」(āi shēng tàn qì) — than ngắn thở dài, ủ rũ."),
        ("言过其实", ["无独有偶", "出人头地", "唉声叹气"], "「言过其实」(yán guò qí shí) — nói quá sự thật, không thể tin hoàn toàn."),
        ("出人头地", ["安分守己", "寸步不离", "无独有偶"], "「出人头地」(chū rén tóu dì) — vượt trội hơn người, thành đạt (nghĩa của 「望子成龙」)."),
        ("无独有偶", ["言过其实", "寸步不离", "无可奈何"], "「无独有偶」(wú dú yǒu ǒu) — trùng hợp có đôi (thường mang nghĩa chê)."),
        ("寸步不离", ["出人头地", "安分守己", "唉声叹气"], "「寸步不离」(cùn bù bù lí) — tình cảm sâu đậm, không rời nhau nửa bước."),
        ("安分守己", ["无可奈何", "出人头地", "言过其实"], "「安分守己」(ānfèn shǒujǐ) — cả đời an phận thủ thường, hiền lành lương thiện."),
        ("无可奈何", ["唉声叹气", "无独有偶", "寸步不离"], "「无可奈何」(wúkě nàihé) — bất lực, không biết làm sao khi con kiên quyết không học đàn."),
    ]
    for raw, (ans, dists, exp) in zip(l8_ex9, l8_ex9_spec):
        items.append(make_item(8, 161, raw, ans, dists, exp))

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

    from collections import Counter
    print(f"Đã xuất {len(items)} câu fill_blank -> {OUT_PATH}")
    print("Phân bố theo bài:", dict(sorted(Counter(x["lesson"] for x in items).items())))


if __name__ == "__main__":
    main()
