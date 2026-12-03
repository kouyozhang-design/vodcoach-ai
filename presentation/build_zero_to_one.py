#!/usr/bin/env python3
"""探究発表。ピーター・ティール『Zero to One』が本体。

締めの一例だけ、Cursorで作っているものを置く。アプリ紹介にはしない。
用語の定義、出典の長文、進行の注意はスライドに置かない。
確認できない数字は入れない。売上と利用者数は置かない。
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

FONT = "游ゴシック"
OUT_DIR = Path(__file__).resolve().parent

INK = RGBColor(0x0C, 0x0E, 0x12)
INK_CARD = RGBColor(0x17, 0x1A, 0x21)
PAPER = RGBColor(0xF3, 0xEF, 0xE6)
PAPER_CARD = RGBColor(0xFF, 0xFC, 0xF7)
INK_TEXT = RGBColor(0x14, 0x16, 0x1C)
CREAM = RGBColor(0xF6, 0xF1, 0xE7)
VERM = RGBColor(0xFF, 0x4B, 0x2B)
GOLD = RGBColor(0xE3, 0xC2, 0x7A)
MUTED_ON_INK = RGBColor(0xA3, 0x9E, 0x96)
MUTED_ON_PAPER = RGBColor(0x6F, 0x6A, 0x62)

W = 13.333333
H = 7.5
VISIBLE = 14


def set_run_font(run, size: int, color: RGBColor, bold: bool = False) -> None:
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = False
    run.font.color.rgb = color
    run.font.name = FONT
    r_pr = run._r.get_or_add_rPr()
    r_pr.set("lang", "ja-JP")
    r_pr.set("altLang", "en-US")
    for tag in ("latin", "ea", "cs"):
        node = r_pr.find(qn(f"a:{tag}"))
        if node is None:
            node = r_pr.makeelement(qn(f"a:{tag}"))
            r_pr.append(node)
        node.set("typeface", FONT)


def paint(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, x, y, w, h, color: RGBColor, rounded: float | None = None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded is not None else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    if rounded is not None:
        try:
            shape.adjustments[0] = rounded
        except Exception:
            pass
    return shape


def write(
    slide,
    x,
    y,
    w,
    h,
    lines: list[str],
    size: int,
    color: RGBColor,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    spacing: float = 1.0,
    anchor: str = "t",
):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    try:
        tf._txBody.bodyPr.set("anchor", {"t": "t", "ctr": "ctr", "b": "b"}[anchor])
    except Exception:
        pass
    tf.clear()
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        run = p.add_run()
        run.text = line
        set_run_font(run, size, color, bold)
    return shape


def kicker(slide, text: str) -> None:
    write(slide, 0.72, 0.38, 11.8, 0.36, [text], 15, VERM, bold=True)


def footer(slide, page: int, dark: bool) -> None:
    color = MUTED_ON_INK if dark else MUTED_ON_PAPER
    write(slide, 0.72, 7.08, 6.5, 0.28, ["ゼロからイチ"], 12, color)
    write(slide, 10.2, 7.08, 2.4, 0.28, [f"{page:02d}  /  {VISIBLE:02d}"], 12, color, align=PP_ALIGN.RIGHT)


def new_slide(prs, dark: bool):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    paint(slide, INK if dark else PAPER)
    rect(slide, 0, 0, 0.08, H, VERM)
    return slide


def notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text.strip()


TERMS: dict[str, dict[str, str]] = {
    "水平進歩": {
        "reading": "すいへいしんぽ",
        "one": "すでにあるものを、横に増やすこと。1をnにする。",
        "deep": "グローバリゼーションがこれにあたる。ティールは、中国が先進国のやり方を持ってくる動きを、この型の代表として書いている。コピーがどれだけ上手くても、最初の一つにはならない。",
    },
    "垂直進歩": {
        "reading": "すいちょくしんぽ",
        "one": "まだ無いものを作ること。0から1にする。技術はこちら。",
        "deep": "本の題のゼロ・トゥ・ワンは、この垂直の一歩。一度しか起きない、とティールは書く。次のビル・ゲイツはOSを作らず、次のザッカーバーグは同じ交流の場を作らない、という対比で説明している。",
    },
    "独占": {
        "reading": "どくせん",
        "one": "代わりがいないくらい、一つのことを良くした状態。",
        "deep": "価格を吊り上げるだけの独占と、新しいものを作った結果の独占を、ティールは分けている。成功した会社は、それぞれ違う問題を解いてこちらに着く。失敗した会社は、競争から抜け出せなかった点で似ている。",
    },
    "10倍": {
        "reading": "じゅうばい",
        "one": "一番近い代わりより、ある大切な点で10倍良い、という目安。",
        "deep": "本の経験則。PayPalはeBayでの売買を少なくとも10倍楽にした。Amazonは当時の店より少なくとも10倍の本を置いた。Appleのタブレットは、それまでの携帯端末から大きく飛んだ。10倍に届かない改良は、競争の中に残る。",
    },
    "ネットワーク効果": {
        "reading": "ねっとわーくこうか",
        "one": "使う人が増えるほど、そのもの自体が便利になること。",
        "deep": "本はFacebookを例にしている。人が少ないうちは価値が薄いので、最初の市場は小さく濃い方が立ちやすい。",
    },
    "規模の経済": {
        "reading": "きぼのけいざい",
        "one": "もう一人に届けるコストが、ほとんど増えないこと。",
        "deep": "ソフトのように、最初を作る費用が大きく、次を配る費用が小さい事業で効く。競争の激しい店とは、費用の形が違う。",
    },
    "秘密": {
        "reading": "ひみつ",
        "one": "大切で、まだ広く同意されていないこと。難しいが、不可能ではない。",
        "deep": "誰も作っていない価値のある会社への正しい答えは、必ず秘密だとティールは書く。自然についての秘密と、人についての秘密がある。探した人にしか見つからない。",
    },
    "確定的楽観": {
        "reading": "かくていてきらっかん",
        "one": "未来は良くなるし、その中身を計画できる、という見方。",
        "deep": "ティールは未来の見方を四つに分ける。確定的楽観は、1950年代から60年代のアメリカ。確定的悲観は、コピーして伸ばす側で、中国をここに置いている。不定的悲観はヨーロッパの官僚。不定的楽観は、その後のアメリカで、何が来るか分からないから選択肢を広く持つ。区分はティールの見立て。",
    },
}


SLIDES: list[dict] = [
    {
        "n": 1,
        "seconds": 25,
        "terms": [],
        "spoken": """ゼロからイチ、で話します。
ピーター・ティールの本です。2014年。共著者はブレイク・マスターズ。スタンフォードの授業のノートがもとになっています。
スタートアップの本に見えます。中身は、まだ無いものをどう作るか、です。""",
    },
    {
        "n": 2,
        "seconds": 35,
        "terms": ["水平進歩", "垂直進歩"],
        "spoken": """進歩には、二つあります。
横に増やすのが、1をnにすること。水平進歩です。すでにあるものを、別の場所へ持っていく。グローバリゼーション。ティールは、中国が先進国のやり方を持ってくる動きを、この型として書いています。
縦に進むのが、0から1。垂直進歩です。まだ無いものを作る。技術はこちらです。
コピーがどれだけ上手くても、最初の一つにはなりません。次のビル・ゲイツは、オペレーティングシステムを作らない。次のザッカーバーグは、同じ交流の場を作らない。本はそう対比しています。""",
    },
    {
        "n": 3,
        "seconds": 40,
        "terms": [],
        "spoken": """ティールが人に聞く問いがあります。
ほとんどの人が賛成しない、でも大切な真実は何か。
ビジネスにすると、誰も作っていない、価値のある会社は何か。
良い答えは、本当で、しかもまだ人気がありません。人気の意見を逆さにするだけだと、ひねくれです。本には、群衆に逆らうことより、自分で考えることの方が異端だ、とあります。""",
    },
    {
        "n": 4,
        "seconds": 35,
        "terms": ["独占"],
        "spoken": """小説の書き出しに、幸せな家族はみな似ていて、不幸な家族はそれぞれ違う、というものがあります。トルストイです。
ティールは、会社の話でこれをひっくり返します。
成功した会社は、みんな違う。それぞれ、ほかが解いていない問題を解いて、代わりのいない場所に着く。その状態を、独占と呼びます。
失敗した会社の方は似ています。競争から、抜け出せなかった。
ここでいう独占は、新しいものを作った結果です。ただ価格を吊り上げるだけの話とは、本は分けています。""",
    },
    {
        "n": 5,
        "seconds": 35,
        "terms": [],
        "spoken": """完全な競争では、値段が費用の近くまで落ちて、利益が残らなくなります。
ティールは、航空会社とGoogleの検索を比べています。航空は、たくさんの人を運ぶ。代わりの会社があるので、利益は薄い。検索のGoogleは、近い代わりがなかった。
独占側は、自分を大きい市場の一部に見せる。競争している側は、自分を特別に見せる。本はその対比も書いています。あるレストランは、この街で唯一のイギリス料理だ、と言う。""",
    },
    {
        "n": 6,
        "seconds": 40,
        "terms": ["10倍", "ネットワーク効果", "規模の経済"],
        "spoken": """代わりがいないところへ行く目安を、本は置いています。一番近い代わりより、ある点で10倍良いこと。
PayPalは、eBayでの売り買いを、少なくとも10倍楽にした。Amazonは、当時の店より少なくとも10倍の本を置いた。Appleのタブレットは、それまでの携帯端末から大きく飛んだ。
使う人が増えるほど便利になるのが、ネットワーク効果です。本はFacebookを挙げています。もう一人に届ける費用がほとんど増えないのが、規模の経済です。ブランドだけでは足りません。ジョブズがAppleに戻ったとき、10倍飛びそうな少数に絞った、とティールは書いています。""",
    },
    {
        "n": 7,
        "seconds": 45,
        "terms": [],
        "spoken": """大きい市場の1%を取る、は危険な言い方だ、と本は言います。小さい市場を、取り切る。
PayPalは、最初から世界中の送金を取りにいきませんでした。母国へお金を送る人たちは、回数が少なかった。見つけたのは、eBayで毎日売買している人たちです。パワーセラー。約2万人。オークションが毎日終わり、買うのも売るのも多い。
Facebookは、一つの大学から始まった。Amazonは本を売り、そのあと近いもの、CD、映像、ソフトへ広がった。eBay自身も、最初はビーニーベイビーズの取引で、小さい市場を取りにいった、と書いています。""",
    },
    {
        "n": 8,
        "seconds": 30,
        "terms": [],
        "spoken": """最初に出した人が有利、とよく言われます。
ティールは、それは手段であって、目標ではない、と言います。欲しいのは、この先10年、20年残る立場です。その市場で、最後の大きな改良をする。最初の一歩より、最後まで残る改良。""",
    },
    {
        "n": 9,
        "seconds": 40,
        "terms": ["秘密"],
        "spoken": """誰も作っていない会社への、正しい答え。それは必ず秘密です。
大切で、まだ知られていない。難しい。でも、不可能ではない。
自然についての秘密と、人についての秘密があります。
秘密はもう無い、と思わせる流れを、ティールは四つ挙げています。少しずつしか評価されないこと。間違えるのが怖いこと。もう安心だと思うこと。才能のある人は、もう見つけているはずだと思うこと。
秘密は、探した人にしか見つかりません。""",
    },
    {
        "n": 10,
        "seconds": 40,
        "terms": ["確定的楽観"],
        "spoken": """運がすべてなら、この本を読む理由は無い、とティールは書いています。
未来の見方を、四つに分けます。
計画できて、良くなる。確定的楽観です。1950年代から60年代のアメリカを、こちらに置いています。
計画できて、厳しい。コピーして伸ばす側で、中国をこちらに置いています。
計画できず、厳しい。ヨーロッパの官僚。
計画できず、でも何とかなる。その後のアメリカです。何が来るか分からないから、選択肢を広く持つ。履歴書を、十年厚くする。特定の何かを作る準備には、なっていない。
スタートアップは、偶然に任せず、小さい範囲なら自分で決められる、いちばん大きい仕事だ、と書いています。人は、宝くじではない。""",
    },
    {
        "n": 11,
        "seconds": 35,
        "terms": [],
        "spoken": """2000年代の初め、次は再生可能エネルギーだ、と多くの人が言いました。クリーンテックの多くは、そのあと失敗しています。
技術が、10倍ではなかった。Solyndraの筒型の太陽電池は、平板ほど光を取り込めなかった。市場も、最初から世界の太陽電池で、小さい穴が無かった。
テスラを、ティールは対比して書いています。技術は、一つの部品ではなく、まとめたこと。イーロン・マスクは、タイミングを一度きりだと見た。最初の市場は、高い電気のスポーツカー。売り方も、自分たちで持った。秘密は、環境の技術が、環境の話である以上に、人が欲しいものの話だった、ということです。""",
    },
    {
        "n": 12,
        "seconds": 30,
        "terms": [],
        "spoken": """もう一つ、人の話です。
Googleで高い給料がもらえる人が、あなたの会社の20人目になる理由は何か。
株式、賢い同僚、難しい問題。その言葉は、どの会社でも言えます。ティールは、答えは一人ずつ違う、と書いています。使命と、一緒に働く人。PayPalでは、デジタルな通貨に魅せられていることが要りました。""",
    },
    {
        "n": 13,
        "seconds": 30,
        "terms": [],
        "spoken": """自分も、その問いの前にいます。
見た試合から、次の一手は言えるか。専門の人の仕事だったことを、言葉から始められるか。
それを、Cursorでゼロから作っています。名前はVODCoachです。まだ、1の途中です。機能の話は、ここまでです。""",
    },
    {
        "n": 14,
        "seconds": 25,
        "terms": [],
        "spoken": """ゼロからイチは、才能の話で終わっていません。
まだ同意されていない、大切なことを、一つ見つける。
自分なら、何を反対されますか。
［ここで終える］""",
    },
]


QA = [
    (
        "独占は、悪いことでは。",
        "価格を吊り上げるだけの独占と、代わりがいないものを作った結果は、本の中で分けられています。ティールが勧めているのは、後者です。",
    ),
    (
        "競争した方が、利用者は得では。",
        "利用者にとって競争が便利なことと、作る側に利益が残ることは、別だと本は言います。航空は多くの人を運び、利益は薄い。検索は近い代わりがなかった。",
    ),
    (
        "約2万人は、本当に本の数字か。",
        "eBayのパワーセラーについて、本がその規模を挙げています。売上や、今日の利用者数ではありません。",
    ),
    (
        "高校生に、会社の話は早くないか。",
        "履歴書を厚くする話は、この部屋の話でもあります。特定の何かを作る準備に、なっているか。ティールはその問いを、学生に向けて書いています。",
    ),
    (
        "VODCoachとは。",
        "試合を見たあと、次の一手を言葉で返すものです。今日は、ゼロからイチを作っている途中の一例です。機能と、売上と、利用者数は話しません。",
    ),
    (
        "クリーンテックは、全部だめだったのか。",
        "本は、多くが七つの問いに答えられなかった、と書いています。テスラは、高い電気スポーツカーという小さい市場から入った側として対比されています。",
    ),
]


def note_for(slide: dict) -> str:
    if slide["terms"]:
        block = "\n".join(
            f"{name}（{TERMS[name]['reading']}）: {TERMS[name]['one']}" for name in slide["terms"]
        )
    else:
        block = "このスライドで新しく出す用語はない。"
    return f"""スライド {slide['n']} / {VISIBLE}。目安 {slide['seconds']}秒。

{slide['spoken'].strip()}

用語:
{block}
"""


def build(prs: Presentation) -> None:
    s = new_slide(prs, True)
    write(s, 0.72, 1.55, 11.5, 0.34, ["探究発表"], 16, GOLD, bold=True)
    write(s, 0.72, 2.05, 12, 1.35, ["ゼロからイチ"], 60, CREAM, bold=True)
    rect(s, 0.74, 3.55, 2.05, 0.035, VERM)
    write(s, 0.72, 3.9, 11.5, 1.3, ["まだ無いものを、作る。"], 28, CREAM)
    write(s, 0.72, 5.5, 11, 0.4, ["Peter Thiel　Zero to One"], 16, GOLD)
    notes(s, note_for(SLIDES[0]))

    s = new_slide(prs, False)
    kicker(s, "二つの進歩")
    write(s, 0.72, 1.55, 12, 1.3, ["0 から 1。"], 48, INK_TEXT, bold=True)
    write(s, 0.72, 3.05, 12, 1.0, ["1 から n。"], 36, MUTED_ON_PAPER, bold=True)
    write(s, 0.72, 4.8, 11.5, 1.2, ["新しいものは、コピーの先にない。"], 22, INK_TEXT)
    footer(s, 2, False)
    notes(s, note_for(SLIDES[1]))

    s = new_slide(prs, True)
    kicker(s, "問い")
    write(s, 0.72, 1.7, 12, 2.8, ["反対される、", "大切な真実は何か。"], 44, CREAM, bold=True, spacing=1.05)
    footer(s, 3, True)
    notes(s, note_for(SLIDES[2]))

    s = new_slide(prs, True)
    kicker(s, "独占")
    write(s, 0.72, 1.85, 12, 2.6, ["幸せな会社は、", "みんな違う。"], 48, CREAM, bold=True, spacing=1.05)
    footer(s, 4, True)
    notes(s, note_for(SLIDES[3]))

    s = new_slide(prs, False)
    kicker(s, "競争")
    rect(s, 0.72, 1.55, 5.7, 4.3, PAPER_CARD, rounded=0.06)
    write(s, 1.0, 1.85, 5.15, 0.4, ["航空"], 16, VERM, bold=True)
    write(s, 1.0, 2.7, 5.15, 2.2, ["多くの人を、運ぶ。", "利益は、薄い。"], 28, INK_TEXT, bold=True, spacing=1.15)
    rect(s, 6.7, 1.55, 5.9, 4.3, INK, rounded=0.06)
    write(s, 6.98, 1.85, 5.35, 0.4, ["検索"], 16, GOLD, bold=True)
    write(s, 6.98, 2.7, 5.35, 2.2, ["近い代わりが、", "なかった。"], 28, CREAM, bold=True, spacing=1.15)
    footer(s, 5, False)
    notes(s, note_for(SLIDES[4]))

    s = new_slide(prs, True)
    kicker(s, "10倍")
    write(s, 0.72, 1.45, 12, 1.5, ["10倍、良くする。"], 44, CREAM, bold=True)
    write(s, 0.72, 3.4, 12, 2.2, ["PayPal。", "Amazon。", "Apple。"], 32, GOLD, spacing=1.15)
    footer(s, 6, True)
    notes(s, note_for(SLIDES[5]))

    s = new_slide(prs, False)
    kicker(s, "最初の市場")
    write(s, 0.72, 1.6, 12, 2.2, ["小さく、取り切る。"], 44, INK_TEXT, bold=True)
    write(s, 0.72, 4.2, 12, 1.5, ["eBayのパワーセラー。", "約2万人。"], 28, INK_TEXT, spacing=1.2)
    footer(s, 7, False)
    notes(s, note_for(SLIDES[6]))

    s = new_slide(prs, True)
    kicker(s, "最後に残る改良")
    write(s, 0.72, 1.9, 12, 2.6, ["最初より、", "最後の大きな一歩。"], 44, CREAM, bold=True, spacing=1.05)
    footer(s, 8, True)
    notes(s, note_for(SLIDES[7]))

    s = new_slide(prs, True)
    kicker(s, "秘密")
    write(s, 0.72, 1.85, 12, 2.4, ["難しい。", "でも、できる。"], 52, CREAM, bold=True, spacing=1.02)
    footer(s, 9, True)
    notes(s, note_for(SLIDES[8]))

    s = new_slide(prs, False)
    kicker(s, "未来")
    write(s, 0.72, 1.7, 12, 2.4, ["人は、", "宝くじではない。"], 48, INK_TEXT, bold=True, spacing=1.02)
    write(s, 0.72, 4.8, 11.5, 1.0, ["履歴書は厚くなる。作るものは、まだ無い。"], 22, MUTED_ON_PAPER)
    footer(s, 10, False)
    notes(s, note_for(SLIDES[9]))

    s = new_slide(prs, True)
    kicker(s, "テスラ")
    write(s, 0.72, 1.6, 12, 2.4, ["高いスポーツカーから、", "入った。"], 40, CREAM, bold=True, spacing=1.08)
    write(s, 0.72, 4.7, 11.5, 1.0, ["クリーンテックの多くは、そこで失敗した。"], 20, MUTED_ON_INK)
    footer(s, 11, True)
    notes(s, note_for(SLIDES[10]))

    s = new_slide(prs, False)
    kicker(s, "人")
    write(s, 0.72, 1.85, 12, 2.6, ["20人目は、", "なぜ来るか。"], 48, INK_TEXT, bold=True, spacing=1.05)
    footer(s, 12, False)
    notes(s, note_for(SLIDES[11]))

    s = new_slide(prs, True)
    kicker(s, "途中")
    write(s, 0.72, 1.7, 12, 2.2, ["次の一手は、", "言えるか。"], 44, CREAM, bold=True, spacing=1.05)
    write(s, 0.72, 4.6, 11.5, 1.0, ["Cursor　/　VODCoach"], 20, GOLD)
    footer(s, 13, True)
    notes(s, note_for(SLIDES[12]))

    s = new_slide(prs, True)
    write(s, 0.72, 1.85, 12, 2.6, ["自分は、", "何を反対される？"], 44, CREAM, bold=True, spacing=1.05)
    footer(s, 14, True)
    notes(s, note_for(SLIDES[13]))

    s = new_slide(prs, False)
    kicker(s, "質問")
    qs = [q for q, _ in QA]
    for i, q in enumerate(qs):
        col = i % 2
        row = i // 2
        x = 0.72 + col * 6.2
        y = 1.15 + row * 1.7
        rect(s, x, y, 5.9, 1.45, PAPER_CARD, rounded=0.08)
        write(s, x + 0.28, y, 5.35, 1.45, [q], 18, INK_TEXT, bold=True, anchor="ctr")
    s._element.set("show", "0")
    qa_notes = ["質問が来たときの答え。\n"]
    for q, a in QA:
        qa_notes.append(f"Q. {q}\n{a}\n")
    notes(s, "\n".join(qa_notes))


def spoken_chars(text: str) -> int:
    kept = []
    skip = False
    for ch in text:
        if ch == "［":
            skip = True
            continue
        if ch == "］":
            skip = False
            continue
        if skip or ch.isspace():
            continue
        kept.append(ch)
    return len(kept)


def manuscript() -> str:
    total = sum(s["seconds"] for s in SLIDES)
    speech = sum(spoken_chars(s["spoken"]) for s in SLIDES)
    lines = [
        "# ゼロからイチ　発表原稿",
        "",
        "探究発表。ピーター・ティール、ブレイク・マスターズ『Zero to One』（2014年。日本語版は『ゼロ・トゥ・ワン』）。",
        f"本編は{VISIBLE}枚。読み上げの目安は {total // 60}分{total % 60:02d}秒、本文は約{speech}字。角括弧は声に出さない。",
        "質問用のスライドはファイルの最後にあり、スライドショーでは出ない。進行の注意は、スライドには書いていない。",
        "",
        "本体は本の主張と、本に出てくる例。締めの一例だけ、Cursorで作っているVODCoachに触れる。機能、売上、利用者数は話さない。",
        "",
        "用語の意味はセリフに入っている。下の説明は準備のとき用。",
        "",
        "## セリフ",
        "",
    ]
    for slide in SLIDES:
        lines += [f"### {slide['n']}　{slide['seconds']}秒", "", slide["spoken"].strip(), ""]
        for name in slide["terms"]:
            term = TERMS[name]
            lines += [f"{name}（{term['reading']}）。{term['one']}", "", term["deep"], ""]
    lines += ["## 聞かれたら", ""]
    for q, a in QA:
        lines += [q, "", a, ""]
    lines += [
        "## 本から採った例",
        "",
        "主張は要約。長い原文は載せていない。",
        "",
        "水平の1からnと、垂直の0から1。グローバリゼーションと、中国が先進国の型を持ってくる、というティールの対比。次のビル・ゲイツはOSを作らず、次のザッカーバーグは同じ交流の場を作らない、という対比。",
        "",
        "面接の問い。ほとんどの人が賛成しない、大切な真実は何か。ビジネス版は、誰も作っていない価値のある会社は何か。群衆に逆らうより、自分で考える方が異端だ、という一文。",
        "",
        "トルストイの『アンナ・カレーニナ』の書き出しを、会社についてひっくり返したもの。成功した会社はそれぞれ違い、失敗した会社は競争から抜け出せなかった点で似ている。",
        "",
        "航空会社とGoogleの検索。代わりがある事業は利益が薄く、近い代わりが無い事業は残る。独占側は自分を大きく見せず、競争側は自分を特別に見せる。イギリス料理店のたとえ。売上や利益率の具体的な数字は、版によって引き方が揺れるので置いていない。",
        "",
        "10倍。PayPalはeBayでの売買を少なくとも10倍楽にした。Amazonは少なくとも10倍の本を置いた。Appleのタブレットは、それまでの携帯端末から大きく飛んだ。ネットワーク効果の例はFacebook。ブランドだけでは独占にならない。ジョブズが戻ったAppleは、10倍飛びそうな少数に絞った。",
        "",
        "小さい市場を取り切る。大きい市場の1%は危険な言い方。PayPalは、送金の回数が少ない仕送りより、eBayのパワーセラー約2万人を取った。Facebookは一つの大学から。Amazonは本のあと、CD、映像、ソフト。eBayはビーニーベイビーズ。",
        "",
        "最初に動くことは手段で、目標は10年、20年残る最後の大きな改良。",
        "",
        "秘密。自然についての秘密と、人についての秘密。秘密が無いと思わせる四つの流れ。少しずつの評価、失敗への恐れ、安心、もう見つかっているはずだという思い。",
        "",
        "未来の四区分。確定的楽観は1950年代から60年代のアメリカ。確定的悲観に中国。不定的悲観にヨーロッパ。不定的楽観に、その後のアメリカ。履歴書を厚くしても、特定のものを作る準備にならない。人は宝くじではない。区分はティールの見立て。",
        "",
        "クリーンテックの失敗。Solyndraの筒型太陽電池は、平板ほど光を取り込めなかった。テスラは、部品をまとめたこと、一度きりのタイミング、高い電気スポーツカー、自前の売り方、環境以上に人が欲しいものだったという秘密。",
        "",
        "20人目のエンジニアは、なぜ来るか。PayPalでは、デジタルな通貨に魅せられていることが要った。",
        "",
        "VODCoachは、試合を見たあと次の一手を言葉で返すもの。Cursorで作っている途中、という一例。売上と利用者数は、この原稿にもスライドにも無い。",
        "",
        "## 用語",
        "",
    ]
    for name, term in TERMS.items():
        lines += [f"### {name}（{term['reading']}）", "", term["one"], "", term["deep"], ""]
    return "\n".join(lines)


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    prs.core_properties.title = "ゼロからイチ"
    prs.core_properties.subject = "探究発表　Zero to One"
    prs.core_properties.category = "探究発表"
    build(prs)
    pptx = OUT_DIR / "ZeroToOne_探究発表.pptx"
    md = OUT_DIR / "ZeroToOne_発表原稿.md"
    prs.save(pptx)
    md.write_text(manuscript(), encoding="utf-8")
    speech = sum(spoken_chars(s["spoken"]) for s in SLIDES)
    seconds = sum(s["seconds"] for s in SLIDES)
    hidden = sum(1 for s in prs.slides if s._element.get("show") == "0")
    print(f"slides={len(prs.slides)} hidden={hidden} speech_chars={speech} planned_sec={seconds}")
    print(pptx)
    print(md)


if __name__ == "__main__":
    main()
