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


def make_item(lesson, page, sentence, answer, distractors, explanation, translation_vi, source="pdf", needs_review=False):
    sent = clean_sentence(sentence)
    assert sent.count("（ ）") == 1, f"L{lesson} phải có đúng 1 chỗ trống: {sent}"
    ans = nfc(answer)
    dists = [nfc(x) for x in distractors if nfc(x) != ans]
    assert len(dists) == 3 and len(set(dists)) == 3, f"L{lesson} distractors lỗi ({ans}): {dists}"
    trans = nfc(translation_vi)
    assert trans, f"L{lesson} thiếu translation_vi cho câu: {sent}"
    return {
        "lesson": lesson,
        "page": page,
        "source": source,
        "needs_review": needs_review,
        "sentence": sent,
        "answer": ans,
        "distractors": dists,
        "explanation": nfc(explanation),
        "translation_vi": trans,
    }


def main():
    items = []

    # =========================================================================
    # BÀI 1 — Han ngu Boya CC1 (1).pdf (tr. 15–16)
    # =========================================================================
    l1_ex5 = load_ex(1, 5)["items"]  # 选词填空 1: 盯 凑 撅 皱 引 投 抹 咽 甩 待
    l1_ex5_spec = [
        ("皱", ["盯", "撅", "甩"], "「皱眉头」(zhòu méitóu) — nhíu mày.",
         "Mọi việc ngày càng khó giải quyết, Chủ nhiệm Vương bất giác nhíu mày."),
        ("撅", ["皱", "抹", "咽"], "「撅着嘴」(juē zhe zuǐ) — bĩu môi, tỏ vẻ không vui.",
         "Đứa bé kia cứ bĩu môi, xem chừng nó không được vui lắm."),
        ("凑", ["投", "引", "待"], "「凑近」(còu jìn) — ghé sát lại gần tai để nói nhỏ.",
         "Anh ấy ghé sát lại gần tai Tiểu Vương, nói mấy câu."),
        ("引", ["凑", "投", "盯"], "「引得大家笑了起来」(yǐn) — khiến/làm cho mọi người bật cười.",
         "Câu nói này của lão Lý khiến mọi người bật cười."),
        ("抹", ["甩", "咽", "撅"], "「把嘴一抹」(mǒ) — quệt/lau miệng một cái rồi đi luôn.",
         "Anh ta ăn cơm xong quệt miệng một cái rồi đi thẳng, ngay cả một tiếng \"cảm ơn\" cũng không nói."),
        ("咽", ["抹", "甩", "盯"], "「咽不下去」(yàn) — thuốc đắng quá không nuốt trôi được.",
         "Thuốc đắng thế này, tôi thật sự không nuốt trôi nổi."),
        ("盯", ["凑", "投", "皱"], "「盯着照片」(dīng) — nhìn chằm chằm vào bức ảnh trên tường.",
         "Anh ấy nhìn chằm chằm vào bức ảnh trên tường, chẳng nói một lời."),
        ("甩", ["抹", "撅", "凑"], "「一甩头」(shuǎi) — hất đầu quay đi vì giận/gấp.",
         "Cô ấy nóng nảy rồi, hất đầu một cái là bỏ đi ngay."),
        ("待", ["引", "投", "盯"], "「平等待人」(dài rén) — đối xử bình đẳng với mọi người.",
         "Chúng ta nên đối xử bình đẳng với mọi người."),
        ("投", ["凑", "引", "待"], "「把目光投到……身上」(tóu) — hướng/dồn ánh mắt về phía tên trộm.",
         "Mọi người đều dồn ánh mắt về phía tên trộm kia."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l1_ex5, l1_ex5_spec):
        items.append(make_item(1, 15, raw, ans, dists, exp, trans))

    l1_ex6 = load_ex(1, 6)["items"]  # 选词填空 2: 深邃 深刻 提示 提醒 得意 满意 忧愁 忧郁 嘲笑 讥笑
    l1_ex6_spec = [
        ("满意", ["得意", "忧愁", "深邃"], "「很满意」(mǎnyì) — hài lòng; ông chủ không hài lòng vì tiết lộ chuyện công ty.",
         "Anh ta đem chuyện trong công ty kể cho người ngoài, ông chủ rất không hài lòng về anh ta."),
        ("提示", ["提醒", "嘲笑", "得意"], "「提示一下」(tíshì) — gợi ý khi nghĩ mãi không ra.",
         "Cô ấy thích tự mình suy nghĩ giải quyết vấn đề, khi thật sự nghĩ không ra mới nhờ thầy cô gợi ý một chút."),
        ("得意", ["满意", "忧郁", "深刻"], "「别得意得太早」(déyì) — đừng đắc ý/tự mãn quá sớm khi trận đấu chưa kết thúc.",
         "Trận đấu vẫn chưa kết thúc đâu, bạn đừng đắc ý quá sớm."),
        ("深邃", ["深刻", "忧郁", "得意"], "「目光深邃」(shēnsuì) — ánh mắt sâu thẳm, toát vẻ trí tuệ.",
         "Ánh mắt của cụ già trên bức ảnh thật sâu thẳm, nhìn là biết ngay đây là một bậc cao niên rất có trí tuệ."),
        ("深刻", ["深邃", "满意", "忧愁"], "「问题提得很深刻」(shēnkè) — đặt vấn đề rất sâu sắc.",
         "Tuy tuổi cậu ấy còn nhỏ nhưng đặt vấn đề rất sâu sắc."),
        ("嘲笑", ["提醒", "提示", "得意"], "「嘲笑自己」(cháoxiào) — tự giễu cợt/chế giễu trí nhớ của bản thân (có thể dùng tự trào).",
         "Chút chuyện thế này mà cũng không nhớ nổi, tôi không nhịn được tự giễu cợt cái \"trí nhớ tốt\" của mình."),
        ("忧愁", ["忧郁", "满意", "得意"], "「人人很忧愁」(yōuchóu) — lo lắng, sầu muộn vì việc làm ăn sa sút.",
         "Gần đây việc làm ăn của công ty không tốt, ai nấy đều rất lo âu."),
        ("忧郁", ["忧愁", "深邃", "深刻"], "「性格忧郁」(yōuyù) — tính cách u uất, trầm buồn (thường đi với 性格).",
         "Người có tính cách u sầu thường khá hướng nội."),
        ("讥笑", ["提醒", "提示", "满意"], "「讥笑她」(jīxiào) — chế nhạo, mỉa mai đầy ác ý khiến cô tức giận.",
         "Cô ấy cũng biết những người đó đang chế nhạo mình, nên luôn trừng mắt nhìn, chẳng nói một lời, về sau thậm chí chẳng thèm ngoảnh đầu lại nữa."),
        ("提醒", ["提示", "嘲笑", "讥笑"], "「提醒不要超速」(tíxǐng) — nhắc nhở để tránh mắc lỗi/nguy hiểm trên cao tốc.",
         "Trên đường cao tốc, tôi nhắc nhở Tiểu Vương — người thích lái xe nhanh — đừng chạy quá tốc độ."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l1_ex6, l1_ex6_spec):
        items.append(make_item(1, 15, raw, ans, dists, exp, trans))

    l1_ex8 = load_ex(1, 8)["items"]  # 八、选择正确的答案
    l1_ex8_spec = [
        ("眯眯", ["哈哈", "嘻嘻", "呵呵"], "「笑眯眯」(xiàomīmī) — cười híp mắt, miêu tả ánh mắt hiền hậu.",
         "Nhìn kỹ lại đôi mắt của cha, cảm thấy đôi mắt nhỏ cười híp lại ấy của ông cũng sâu thẳm và huyền bí như bầu trời đêm vậy."),
        ("直到", ["到", "一直", "甚至"], "「直到……才/也」(zhídào) — cho đến khi tôi đắc ý reo lên.",
         "Khi tôi vắt óc suy nghĩ, cảm thấy cái đầu nhỏ căng phồng lên, cha liền khéo léo gợi ý, cho đến khi tôi đắc ý reo lên, ông cũng cười \"hì hì\"."),
        ("启发", ["开发", "打发", "发现"], "「启发他们」(qǐfā) — gợi mở, khai sáng cho các bạn nhỏ đoán câu đố.",
         "Tôi đem câu đố này đi đố lũ bạn nhỏ, sửa câu cuối thành \"trong gương có một chú cún con\", cũng giống cha chớp mở mắt một cái để gợi ý cho chúng."),
        ("不行", ["不能", "不了", "不得"], "「委屈得不行」(bùxíng) — cấu trúc 「Adj + 得不行」 biểu thị mức độ cực kỳ (tủi thân không chịu nổi).",
         "Tôi bỗng thấy tủi thân không chịu nổi, nước mắt cứ thế rơi lộp độp xuống."),
        ("又", ["反", "再", "还"], "「很喜欢，又不肯说」(yòu) — lại (biểu thị hai tình huống tồn tại song song mang tính trái ngược nhẹ).",
         "Chắc chắn là có một món đồ con rất thích, nhưng lại không chịu nói với bố, đúng không nào?"),
        ("中", ["来", "会", "出"], "「猜不中」(cāi bù zhòng) — đoán không trúng.",
         "Bố đoán không trúng đâu, cũng không biến ra được đâu, lần này phải tự con thôi."),
        ("尽", ["到", "完", "透"], "「想尽办法」(xiǎng jìn bànfǎ) — cụm cố định: nghĩ hết mọi cách.",
         "Nói rằng bất kể ông muốn thứ gì, con gái cũng sẽ nghĩ hết mọi cách để \"biến\" ra cho ông."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l1_ex8, l1_ex8_spec):
        items.append(make_item(1, 16, raw, ans, dists, exp, trans))

    # =========================================================================
    # BÀI 6 — Han ngu Boya CC1.pdf (tr. 119–120) + Ôn tập (tr. 9–10)
    # =========================================================================
    l6_ex6 = load_ex(6, 6)["items"]  # 七、选词填空
    l6_ex6_spec = [
        ("奇怪", ["古怪", "懊恼", "犹豫"], "「奇怪」(qíguài) — kỳ lạ: bình thường hoạt bát đột nhiên ít nói, tạo cảm giác ngạc nhiên trung tính.",
         "Anh ấy bình thường là người cởi mở hoạt bát, gần đây bỗng nhiên trở nên ít nói hẳn đi, mọi người đều cảm thấy hơi kỳ lạ."),
        ("束缚", ["约束", "踌躇", "懊悔"], "「束缚」(shùfù) — trói buộc: đi với 「旧的观念」(quan niệm cũ) + 「手脚」.",
         "Trong công cuộc cải cách kinh tế, chúng ta không thể để những quan niệm cũ kỹ trói buộc tay chân mình."),
        ("犹豫", ["古怪", "束缚", "懊恼"], "「犹豫不决」(yóuyù bù jué) — do dự không quyết định được (chú ý: không đặt 踌躇 làm nhiễu vì 踌躇不决 cũng đúng).",
         "Kỳ nghỉ này Tiểu Vương định đi du lịch một ngọn núi nổi tiếng ở miền Nam, nhưng nên đi núi Vũ Di hay núi Nga Mi thì cậu ấy vẫn còn đang do dự chưa quyết được."),
        ("懊悔", ["懊恼", "奇怪", "犹豫"], "「懊悔」(àohuǐ) — hối hận, ăn năn vì đã bỏ lỡ cơ hội du học.",
         "Hai năm trước tôi từng có một cơ hội đi du học nước ngoài, nhưng vì một số lý do mà từ bỏ, giờ nghĩ lại thấy rất hối hận."),
        ("奇怪", ["束缚", "懊悔", "踌躇"], "「表情有些奇怪」(qíguài) — biểu cảm có chút khác thường (không đặt 古怪 làm nhiễu vì sách ôn tập chấp nhận cả hai).",
         "Hôm nay tôi và bạn cùng phòng gặp Tiểu Na trên đường, tôi phát hiện sắc mặt bạn cùng phòng có chút kỳ lạ."),
        ("犹豫", ["约束", "懊恼", "古怪"], "「犹豫着拿不定主意」(yóuyù) — lưỡng lự, dùng tự nhiên trong khẩu ngữ 「真让人着急」.",
         "Sắp hết giờ rồi mà anh ta vẫn cứ lưỡng lự chưa quyết định nổi, thật khiến người ta sốt ruột."),
        ("踌躇", ["犹豫", "古怪", "懊悔"], "「踌躇满志」(chóuchú mǎnzhì) — thành ngữ cố định: đắc ý, mãn nguyện khi đạt được học vị tiến sĩ.",
         "Anh ấy cuối cùng cũng lấy được học vị tiến sĩ, trông dáng vẻ vô cùng đắc ý mãn nguyện."),
        ("束缚", ["约束", "奇怪", "懊恼"], "「束缚起来」(shùfù) — nghĩa đen: trói chặt cơ thể lại để cướp tài sản.",
         "Lũ côn đồ đó sau khi vào nhà liền trói chặt cơ thể chúng tôi lại, rồi bắt đầu cướp bóc tài sản."),
        ("约束", ["束缚", "犹豫", "懊悔"], "「约束学生」(yuēshù) — ràng buộc, đi với 「规章制度」(quy chế, nội quy).",
         "Trường học nào cũng có một số quy chế nội quy để ràng buộc học sinh, điều này có lợi cho con trẻ."),
        ("古怪", ["奇怪", "懊恼", "束缚"], "「样子非常古怪」(gǔguài) — kỳ dị, quái đản, sắc thái tiêu cực/đáng sợ.",
         "Người ngoài hành tinh trong phim có bộ dạng vô cùng kỳ quái, đầu còn to hơn cả thân mình, trông hơi đáng sợ."),
        ("懊悔", ["懊恼", "奇怪", "踌躇"], "「懊悔不已」(àohuǐ bùyǐ) — vô cùng hối hận vì ngày nhỏ chế giễu bạn khuyết tật.",
         "Hồi nhỏ tôi không hiểu chuyện, từng chế giễu một bạn học bị khuyết tật cơ thể, giờ nghĩ lại thấy hối hận khôn nguôi."),
        ("懊恼", ["懊悔", "古怪", "约束"], "「心里懊恼极了」(àonǎo) — bực bội, phiền muộn vì làm mất giấy tờ quan trọng.",
         "Do bất cẩn làm mất hết mấy giấy tờ quan trọng, trong lòng Tiểu Trương bực bội vô cùng."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l6_ex6, l6_ex6_spec):
        items.append(make_item(6, 119, raw, ans, dists, exp, trans))

    l6_ex8 = load_ex(6, 8)["items"]  # 九、选择正确的答案
    l6_ex8_spec = [
        ("浓重", ["浓厚", "浓郁", "浓烈"], "「口音浓重」(nóngzhòng) — giọng địa phương nặng; 浓郁 dùng cho hương thơm, 浓厚 dùng cho hứng thú/màu sắc.",
         "Anh ấy là người Tứ Xuyên, khi nói tiếng phổ thông giọng Tứ Xuyên rất nặng."),
        ("免", ["除", "废", "省"], "「就免了吧」(miǎn) — khẩu ngữ: thôi khỏi/bỏ qua đi.",
         "Hai chúng ta là bạn thân, việc này tôi nhất định giúp, còn chuyện mời tôi đi ăn thì thôi bỏ qua đi nhé."),
        ("尝试", ["试验", "试行", "测试"], "「尝试一下」(chángshì) — thử sức với chuyện mới mẻ; 试验 dùng cho thí nghiệm, 试行 cho chính sách.",
         "Cậu ấy là người có tính hiếu kỳ rất mạnh, chuyện gì mới mẻ cũng muốn thử sức một chút."),
        ("隔绝", ["隔断", "间隔", "隔离"], "「与世隔绝」(yǔ shì géjué) — thành ngữ cố định: tách biệt với thế giới bên ngoài.",
         "Trong cuộc chiến tranh đó, cả làng đều trốn vào rừng sâu, sống cuộc sống tách biệt hoàn toàn với thế giới bên ngoài."),
        ("帧", ["篇", "页", "段"], "「一帧照片」(zhēn) — lượng từ dùng cho tranh ảnh, bức họa.",
         "Người trong bức ảnh này chính là ông bà nội của tôi."),
        ("敏感", ["敏捷", "灵敏", "敏锐"], "「对情绪变化非常敏感」(mǐngǎn) — nhạy cảm với cảm xúc; 敏捷 cho động tác/tư duy, 灵敏 cho máy móc/khứu giác.",
         "Tôi có một đặc điểm là rất nhạy cảm với sự thay đổi cảm xúc của người khác."),
        ("眼色", ["脸色", "神色", "气色"], "「使了一个眼色」(shǐ yǎnsè) — cụm cố định: nháy mắt ra hiệu.",
         "Anh ấy nháy mắt ra hiệu cho chúng tôi một cái, mọi người đều hiểu ý rồi tự tản ra mỗi người một ngả."),
        ("显露", ["显示", "显得", "显现"], "「显露出来的表情」(xiǎnlù) — biểu cảm lộ rõ ra trên khuôn mặt.",
         "Nhìn vẻ mặt lộ rõ trên khuôn mặt anh ấy là có thể biết ngay chuyện hôm nay đã thành công rồi."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l6_ex8, l6_ex8_spec):
        items.append(make_item(6, 120, raw, ans, dists, exp, trans))

    # =========================================================================
    # BÀI 7 — Han ngu Boya CC1.pdf (tr. 140–142) + Ôn tập (tr. 20–21)
    # =========================================================================
    l7_ex6 = load_ex(7, 6)["items"]  # 六、选词填空 (2)
    l7_ex6_spec = [
        ("过程", ["历程", "摸索", "屈服"], "「互相了解的过程」(guòchéng) — quá trình của sự việc thông thường, ngắn hạn.",
         "Các bạn học từ bốn phương tụ họp lại với nhau, đều cần có một quá trình làm quen và thấu hiểu lẫn nhau."),
        ("险峻", ["险恶", "探索", "服从"], "「险峻的高山」(xiǎnjùn) — núi cao và dốc hiểm trở, đối lập với đồng cỏ bằng phẳng.",
         "Tôi thích những ngọn núi cao hiểm trở, và cũng thích những thảo nguyên bằng phẳng."),
        ("服从", ["屈服", "探索", "过程"], "「服从指挥」(fúcóng) — phục tùng mệnh lệnh/chỉ huy, mang trực tiếp tân ngữ.",
         "Tất cả những người tham gia hành động lần này đều bắt buộc phải phục tùng sự chỉ huy của Tổng chỉ huy bộ."),
        ("摸索", ["探索", "历程", "险峻"], "「经过许多年的摸索」(mōsuǒ) — tự mày mò tìm tòi nhiều năm mới đúc kết được kinh nghiệm.",
         "Bạn nghĩ xem, chúng tôi trải qua ngần ấy năm tự mày mò, đến tận bây giờ mới đúc kết được chút kinh nghiệm."),
        ("探索", ["摸索", "服从", "险恶"], "「探索大千世界的奥秘」(tànsuǒ) — khám phá bí ẩn sâu xa của thế giới.",
         "Chương trình mang tên \"Ngắm nhìn thế giới\" này dẫn dắt trẻ em khám phá những điều bí ẩn của thế giới rộng lớn."),
        ("历程", ["过程", "险峻", "摸索"], "「艰苦的战斗历程」(lìchéng) — chặng đường lịch sử dài, gian khổ và phi thường đã trải qua.",
         "Những người lính già ấy không ai quên nổi chặng đường chiến đấu gian khổ từng cùng nhau đi qua mấy chục năm về trước."),
        ("屈服", ["服从", "险恶", "历程"], "「屈服于外界的压力」(qūfú) — cúi đầu khuất phục trước áp lực (dùng cấu trúc 屈服于).",
         "Anh ấy đã khuất phục trước áp lực từ bên ngoài, từ bỏ kế hoạch của mình."),
        ("险恶", ["险峻", "屈服", "过程"], "「处境十分险恶」(xiǎn'è) — hoàn cảnh/tình thế cực kỳ nguy hiểm.",
         "Tình cảnh của cô ấy hiện giờ vô cùng nguy hiểm, chúng ta phải nghĩ hết mọi cách để cứu cô ấy ra."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l7_ex6, l7_ex6_spec):
        items.append(make_item(7, 140, raw, ans, dists, exp, trans))

    l7_ex8 = load_ex(7, 8)["items"]  # 八、选择正确的答案
    l7_ex8_spec = [
        ("怀", ["有", "找", "带"], "「怀着不同的目的」(huái) — mang trong lòng những mục đích khác nhau.",
         "Bốn người ôm ấp những mục đích khác nhau, cùng nhau lên đường."),
        ("更", ["还", "越", "再"], "「行一步盼一步更艰难一步」(gèng) — càng thêm gian nan hơn một bước.",
         "Đường phía đông đường phía tây đường phía nam, trạm năm dặm trạm bảy dặm trạm mười dặm, họ bước một bước mong một bước lại càng gian nan thêm một bước."),
        ("啼", ["叮", "咬", "喊"], "「猿啼狼啸」(yuán tí láng xiào) — vượn hú sói tru.",
         "Gai góc giăng kín lối, rừng rậm che khuất mặt trời, vượn hú sói tru…"),
        ("屈服", ["克服", "征服", "服从"], "「没有害怕屈服」(qūfú) — không hề sợ hãi hay khuất phục.",
         "…họ không hề sợ hãi hay khuất phục."),
        ("迈", ["走", "奔", "跨"], "「迈着匆匆的脚步」(mài) — sải những bước chân vội vã.",
         "Họ luôn sải những bước chân vội vã."),
        ("温暖", ["温和", "和气", "暖和"], "「温暖的渔村」(wēnnuǎn) — làng chài ấm áp (nguyên văn bài khóa).",
         "Họ tạm biệt làng chài ấm áp."),
        ("皑皑", ["苍苍", "蒙蒙", "茫茫"], "「皑皑的雪山」(ái'ái) — núi tuyết trắng xóa.",
         "Băng qua khu rừng rậm ẩm ướt nóng bức, trèo qua những ngọn núi tuyết trắng xóa."),
        ("黯淡", ["黑暗", "发黑", "灰暗"], "「眼神黯淡无光」(àndàn) — ánh mắt tối sầm vô hồn.",
         "Ánh mắt của \"Một Người Nào Đó\" tối sầm vô hồn."),
        ("下", ["起", "住", "出"], "「刻下沧桑」(kè xià) — khắc xuống dấu vết tang thương của năm tháng.",
         "Con dao khắc của năm tháng mài mòn đi sự ngông cuồng thuở thiếu thời của họ, khắc xuống nơi trán và khóe mắt nét tang thương."),
        ("毕竟", ["究竟", "到底", "终于"], "「毕竟」(bìjìng) — suy cho cùng, nhấn mạnh sự thật hiển nhiên (究竟/到底 thường dùng trong câu hỏi).",
         "Suy cho cùng, đây đã là nơi cuối cùng có thể gặp được chốn cư ngụ của con người trên con đường đi tìm tiên quả rồi."),
        ("整整", ["整个", "完整", "全部"], "「整整二十年」(zhěngzhěng) — tròn hai mươi năm, bổ nghĩa cho số lượng thời gian.",
         "Lại trôi qua tròn hai mươi năm nữa…"),
    ]
    for raw, (ans, dists, exp, trans) in zip(l7_ex8, l7_ex8_spec):
        items.append(make_item(7, 141, raw, ans, dists, exp, trans))

    l7_ex9 = load_ex(7, 9)["items"]  # 九、成语/四字格填空
    l7_ex9_spec = [
        ("面面相觑", ["吞吞吐吐", "神采奕奕", "死里逃生"], "「面面相觑」(miànmiàn xiāng qù) — nhìn nhau không nói nên lời trước tình huống khó xử.",
         "Trước tình huống khó xử ấy, hai người họ nhìn nhau ngơ ngác, chẳng biết làm thế nào cho phải."),
        ("神采奕奕", ["面黄肌瘦", "面面相觑", "披荆斩棘"], "「神采奕奕」(shéncǎi yìyì) — tinh thần phấn chấn, rạng rỡ dù đã trải qua nhiều thăng trầm.",
         "Cụ già này cả đời nếm trải nhiều thăng trầm, nhưng trông vẫn tinh thần phấn chấn, rạng rỡ."),
        ("死里逃生", ["风餐露宿", "披荆斩棘", "茹毛饮血"], "「死里逃生」(sǐ lǐ táo shēng) — thoát chết trong gang tấc khi đồng đội đều hy sinh.",
         "Trong trận chiến đấu ấy, đồng đội của ông đều đã hy sinh cả, chỉ có một mình ông thoát chết trong gang tấc."),
        ("披荆斩棘", ["风餐露宿", "死里逃生", "面黄肌瘦"], "「披荆斩棘」(pī jīng zhǎn jí) — chặt gai mở đường, vượt mọi chông gai để tìm nguồn sông.",
         "Trong rừng rậm ở đây vốn chẳng có đường đi, các thành viên đoàn thám hiểm vượt mọi chông gai, trải qua bao gian khổ mới tìm được đầu nguồn con sông này."),
        ("吞吞吐吐", ["面面相觑", "神采奕奕", "风餐露宿"], "「吞吞吐吐」(tūntūntǔtǔ) — nói năng ấp úng, ngập ngừng không rõ ràng.",
         "Cô ấy nói năng ấp a ấp úng suốt nửa buổi, tôi cũng chẳng hiểu được ý cô ấy muốn nói gì."),
        ("风餐露宿", ["茹毛饮血", "披荆斩棘", "死里逃生"], "「风餐露宿」(fēng cān lù sù) — ăn gió nằm sương dài ngày ngoài trời.",
         "Một mình anh ấy ăn gió nằm sương ngoài trời trong thời gian dài, người khác thấy rất khổ cực, nhưng bản thân anh ấy lại không một lời oán trách hay hối hận."),
        ("面黄肌瘦", ["神采奕奕", "风餐露宿", "吞吞吐吐"], "「面黄肌瘦」(miàn huáng jī shòu) — mặt vàng gầy gò, suy dinh dưỡng.",
         "Những người dân vùng thiên tai này ai nấy đều mặt vàng gầy gò, suy dinh dưỡng."),
        ("茹毛饮血", ["风餐露宿", "面黄肌瘦", "披荆斩棘"], "「茹毛饮血」(rú máo yǐn xuè) — ăn lông ở lỗ, cuộc sống thời nguyên thủy.",
         "Những người đó sống cách biệt với văn minh hiện đại, vẫn giữ lối sống ăn lông ở lỗ."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l7_ex9, l7_ex9_spec):
        items.append(make_item(7, 142, raw, ans, dists, exp, trans))

    # =========================================================================
    # BÀI 8 — Han ngu Boya CC1.pdf (tr. 159–161) + Ôn tập (tr. 28–29)
    # =========================================================================
    l8_ex5 = load_ex(8, 5)["items"]  # 六、选词填空 (1)
    # Các câu đơn chỗ trống + tách rõ câu 3 (lấy chỗ trống 1) và câu 6 (lấy chỗ trống 1)
    l8_ex5_custom = [
        (l8_ex5[0], "教导", ["敬业", "用心", "安然"], "「谆谆教导」(jiàodǎo) — ân cần chỉ bảo, dạy dỗ các vận động viên trẻ.",
         "Trước khi ra sân thi đấu, huấn luyện viên còn ân cần chỉ bảo các vận động viên trẻ này phải gạt bỏ hết gánh nặng tâm lý, nhẹ nhàng ra trận."),
        (l8_ex5[1], "敬业", ["义气", "体面", "用心"], "「敬业精神」(jìngyè) — tinh thần kính nghiệp, yêu nghề.",
         "Khi tuyển dụng nhân viên mới, các ông chủ đều rất coi trọng xem ứng viên có tinh thần tận tụy với nghề hay không."),
        ("那个学生就是今年北京市高考文科（ ）。他的全家甚至学校的老师同学都为他感到无上的光荣。",
         "状元", ["顶尖", "美誉", "谬论"], "「高考文科状元」(zhuàngyuán) — thủ khoa khối xã hội kỳ thi đại học.",
         "Em học sinh kia chính là thủ khoa khối xã hội kỳ thi đại học thành phố Bắc Kinh năm nay. Cả gia đình em thậm chí thầy cô và bạn học ở trường đều cảm thấy vô cùng vinh dự cho em."),
        (l8_ex5[3], "用心", ["教导", "敬业", "丝毫"], "「用心良苦」(yòngxīn liángkǔ) — dụng tâm sâu sắc, dày công suy tính.",
         "Để con đạt điểm cao, có những bậc cha mẹ vắt óc suy tính trăm bề, quả thật có thể nói là dụng tâm sâu sắc, nhưng hiệu quả thì sao chứ?"),
        (l8_ex5[4], "踪迹", ["美誉", "谬论", "体面"], "「发现老虎的踪迹」(zōngjì) — phát hiện dấu vết của hổ trong rừng.",
         "Ngày nay, ngay cả ở trong rừng rậm cũng rất khó phát hiện ra dấu vết của loài hổ."),
        ("上海的轻工业一直保持着国内（ ）水平，其产品一直在全国享有美誉。",
         "顶尖", ["无上", "安然", "丝毫"], "「顶尖水平」(dǐngjiān) — trình độ đỉnh cao, hàng đầu trong nước.",
         "Ngành công nghiệp nhẹ của Thượng Hải luôn giữ vững trình độ hàng đầu trong nước, sản phẩm của nó luôn được tiếng thơm trên toàn quốc."),
        (l8_ex5[6], "义气", ["敬业", "体面", "美誉"], "「讲义气」(yìqì) — trọng nghĩa khí, sống vì bạn bè không màng lợi ích cá nhân.",
         "Trong tiểu thuyết võ hiệp Trung Quốc, thông thường ngoài việc thể hiện sự cơ trí, dũng cảm của hiệp khách, còn đặc biệt nhấn mạnh mặt trọng nghĩa khí của họ — cái gọi là \"thấy chuyện bất bình, rút đao tương trợ\", \"vì bạn bè sẵn sàng xả thân\". Họ trọng lẽ phải, nặng tình nghĩa, hoàn toàn không màng đến lợi ích cá nhân của mình."),
        (l8_ex5[7], "体面", ["美誉", "义气", "安然"], "「有失体面」(yǒu shī tǐmiàn) — làm mất thể diện khi mặc đồ rách đi dự tiệc.",
         "Mặc quần áo rách rưới đi dự tiệc chẳng phải là làm mất thể diện sao?"),
        (l8_ex5[8], "谬论", ["美誉", "踪迹", "教导"], "「驳斥……的谬论」(miùlùn) — bác bỏ luận điệu sai trái, hoang đường.",
         "Trong bài viết, ông đã bác bỏ luận điệu sai trái \"người không vì mình, trời tru đất diệt\", đồng thời đề cao tư tưởng \"mọi người vì ta, ta vì mọi người\"."),
        (l8_ex5[9], "安然", ["体面", "敬业", "无上"], "「倒很安然」(ānrán) — gãy chân mà vẫn bình thản như không.",
         "Ngã gãy chân rồi mà cậu lại bình thản quá nhỉ, làm bố mẹ lo lắng cuống quýt cả lên."),
    ]
    for raw, ans, dists, exp, trans in l8_ex5_custom:
        items.append(make_item(8, 159, raw, ans, dists, exp, trans))

    l8_ex6 = load_ex(8, 6)["items"]  # 六（续）选词填空 (2)
    l8_ex6_spec = [
        ("回忆", ["回想", "完满", "相信"], "「留下痛苦的回忆」(huíyì) — làm danh từ tân ngữ sau 「留下」(回想 chỉ là động từ).",
         "Quãng đời ấy đã để lại cho ông những ký ức đau buồn."),
        ("相信", ["信任", "信赖", "回想"], "「相信他说的话全是真的」(xiāngxìn) — tin là thật, mang được mệnh đề làm tân ngữ.",
         "Tôi tin những lời anh ấy nói hoàn toàn là sự thật."),
        ("完满", ["完美", "完备", "信任"], "「完满地完成了各项任务」(wánmǎn) — hoàn thành công việc trọn vẹn, viên mãn.",
         "Chúc mừng mọi người đã hoàn thành viên mãn mọi nhiệm vụ."),
        ("信任", ["相信", "完备", "回忆"], "「信任他们，像信任自己的良心」(xìnrèn) — tin tưởng giao phó cho người (không đặt 信赖 làm nhiễu vì sách ôn tập chấp nhận cả hai).",
         "Chúng tôi tin tưởng họ, giống như tin vào lương tâm của chính mình."),
        ("完备", ["完美", "完满", "信赖"], "「设备还不完备」(wánbèi) — trang thiết bị/thủ tục chưa đầy đủ.",
         "Trang thiết bị của nhà máy mới này vẫn chưa đầy đủ, chưa thể khởi công."),
        ("信赖", ["相信", "完美", "回想"], "「值得信赖的人」(xìnlài) — người đáng tin cậy để nương tựa/giao việc (không đặt 信任 làm nhiễu vì cả hai đều hợp).",
         "Anh ấy là một người đáng tin cậy, giao những công việc này cho anh ấy thì bạn cứ yên tâm đi."),
        ("完美", ["完备", "完满", "回忆"], "「构图十分完美」(wánměi) — bố cục bức tranh đẹp hoàn mỹ không tì vết.",
         "Bố cục bức tranh này vô cùng hoàn mỹ."),
        ("回想", ["相信", "完满", "完备"], "「回想起来」(huíxiǎng) — nhớ lại chuyện mùa hè năm ngoái (không đặt 回忆 làm nhiễu vì 回忆起来 cũng đúng).",
         "Những chuyện mùa hè năm ngoái, giờ anh ấy hồi tưởng lại cứ thấy ngỡ như một giấc mơ vậy."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l8_ex6, l8_ex6_spec):
        items.append(make_item(8, 159, raw, ans, dists, exp, trans))

    l8_ex8 = load_ex(8, 8)["items"]  # 八、选择正确的答案
    l8_ex8_spec = [
        ("任何", ["各", "所有", "每"], "「任何一个行当」(rènhé) — bất kỳ ngành nghề nào.",
         "Dấn thân vào bất kỳ một ngành nghề nào cũng chỉ có thể cắm đầu chăm chỉ làm việc."),
        ("生", ["来", "出", "起"], "「生羡慕别人之心」(shēng) — cấu trúc văn viết 「生……之心」(nảy sinh lòng...).",
         "Có người chỉ nhìn thấy nhà sư ăn bánh bao chứ chẳng thấy nhà sư chịu giới luật, bèn nảy sinh lòng ngưỡng mộ người khác."),
        ("于", ["了", "为", "以"], "「满足于」(mǎnzú yú) — hài lòng với ngành nghề của mình.",
         "Nhiều người hiểu đạo lý tận tụy với nghề không những bản thân hài lòng với ngành nghề của mình, mà còn dạy bảo con cháu noi theo dấu chân của mình…"),
        ("拄", ["挽", "搀", "扶"], "「拄着一根杖」(zhǔ) — chống một cây gậy.",
         "Người ăn mày chống một cây gậy, xách một chiếc bát…"),
        ("藉", ["凭", "因", "由"], "「藉……来……」(jiè) — văn viết: mượn (chuyện quạ mớm mồi) để khuyên răn chữ hiếu.",
         "Đây là bài ca mượn chuyện quạ con mớm mồi báo hiếu để khuyên răn lòng hiếu thảo."),
        ("下去", ["起来", "下来", "过去"], "「独享下去」(xiàqù) — tiếp tục độc hưởng về sau.",
         "Thế nhưng ghét nghèo chuộng giàu e rằng là lẽ thường tình của con người, cái tiếng thơm không chê nhà nghèo e rằng đành để loài chó độc hưởng tiếp vậy."),
        ("所谓", ["所属", "所为", "所有"], "「所谓“高等教育”」(suǒwèi) — cái gọi là “giáo dục đại học”, mang hàm ý mỉa mai.",
         "Có hai người từng thụ hưởng cái gọi là \"giáo dục đại học\"…"),
    ]
    for raw, (ans, dists, exp, trans) in zip(l8_ex8, l8_ex8_spec):
        items.append(make_item(8, 161, raw, ans, dists, exp, trans))

    l8_ex9 = load_ex(8, 9)["items"]  # 九、成语填空
    l8_ex9_spec = [
        ("唉声叹气", ["无可奈何", "安分守己", "言过其实"], "「唉声叹气」(āi shēng tàn qì) — than ngắn thở dài, ủ rũ.",
         "Cả ngày ủ rũ, than ngắn thở dài thì chẳng ích gì đâu, bạn phải phấn chấn lên chứ."),
        ("言过其实", ["无独有偶", "出人头地", "唉声叹气"], "「言过其实」(yán guò qí shí) — nói quá sự thật, không thể tin hoàn toàn.",
         "Những bản tin này e là có chút nói quá sự thật, không thể tin hoàn toàn được."),
        ("出人头地", ["安分守己", "寸步不离", "无独有偶"], "「出人头地」(chū rén tóu dì) — vượt trội hơn người, thành đạt (nghĩa của 「望子成龙」).",
         "Cái gọi là \"vọng tử thành long\" ý chỉ cha mẹ mong muốn con cái thành đạt hơn người."),
        ("无独有偶", ["言过其实", "寸步不离", "无可奈何"], "「无独有偶」(wú dú yǒu ǒu) — trùng hợp có đôi (thường mang nghĩa chê).",
         "Hai người họ một người suốt ngày hút thuốc, một người suốt ngày uống rượu, thật đúng là trùng hợp có đôi."),
        ("寸步不离", ["出人头地", "安分守己", "唉声叹气"], "「寸步不离」(cùn bù bù lí) — tình cảm sâu đậm, không rời nhau nửa bước.",
         "Hai chị em tình cảm sâu đậm, chẳng rời nhau nửa bước."),
        ("安分守己", ["无可奈何", "出人头地", "言过其实"], "「安分守己」(ānfèn shǒujǐ) — cả đời an phận thủ thường, hiền lành lương thiện.",
         "Ông ấy cả đời an phận thủ thường, không ngờ con trai mình lại dám đi cướp ngân hàng!"),
        ("无可奈何", ["唉声叹气", "无独有偶", "寸步不离"], "「无可奈何」(wúkě nàihé) — bất lực, không biết làm sao khi con kiên quyết không học đàn.",
         "Đứa trẻ sống chết cũng không chịu học đàn piano, cha mẹ cũng đành bó tay bất lực."),
    ]
    for raw, (ans, dists, exp, trans) in zip(l8_ex9, l8_ex9_spec):
        items.append(make_item(8, 161, raw, ans, dists, exp, trans))

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

    from collections import Counter
    print(f"Đã xuất {len(items)} câu fill_blank -> {OUT_PATH}")
    print("Phân bố theo bài:", dict(sorted(Counter(x["lesson"] for x in items).items())))


if __name__ == "__main__":
    main()
