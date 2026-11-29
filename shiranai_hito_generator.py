"""
===============================================================================
知らない人ジェネレーター
Copyright (c) 2026 AglaoDev-jp

Licensed under the MIT License.
See LICENSE.txt for the full license text.

This application uses the Python standard library, including Tkinter.
No additional third-party Python packages are required.

- Python
  Python Software Foundation and other contributors.
  See the license notices for the Python version in use.
  https://docs.python.org/3/license.html

- Tkinter / Tcl/Tk
  Tkinter is Python's standard interface to the Tcl/Tk GUI toolkit.
  Tcl/Tk is licensed under the Tcl/Tk License.
  https://www.tcl-lang.org/software/tcltk/license.html

Development of this file was supported by OpenAI's ChatGPT
(including Chat and Work) for design discussions, implementation
assistance, code review, documentation, and refinement.

Special thanks to the developers and contributors of Python,
Tkinter, Tcl/Tk, and all related open-source projects that
made this application possible.
===============================================================================

まだ出会ったことのない、架空の誰かを生み出す。

架空の成人の人物設定を作成し、画像生成AI向けの英語プロンプトと
創作活動に活用できる日本語説明を出力するアプリケーションです。

"""

import random
import tkinter as tk
from dataclasses import dataclass
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

APP_NAME = '知らない人ジェネレーター'
VERSION = '1.0.0'


@dataclass(frozen=True)
class Choice:
    """同じ特徴の英語と日本語を一組にした候補。

    作成後の書き換えを禁止し、年齢や服装の対応表で辞書のキーにも使う。
    """

    en: str
    ja: str


def choices(text):
    """空行を除き、「英語|日本語」の各行を区切って Choice に変換する。"""
    return [Choice(*line.strip().split('|', 1))
            for line in text.strip().splitlines() if line.strip()]


# 英語側が空の候補は、その特徴について指示を加えない。
UNSPECIFIED = Choice('', '指定なし')
MAN = Choice('man', '男性')
WOMAN = Choice('woman', '女性')
GENDERS = [MAN, WOMAN]

# 18〜19歳を含む9区分から先に抽選するため、区分の年数が違っても
# 全年代モードで各区分が選ばれる確率は同じ。年齢の候補は区分と重複管理しない。
ALL_AGES = '全年代'
AGE_BANDS = {
    '18〜19歳': range(18, 20),
    '20代': range(20, 30),
    '30代': range(30, 40),
    '40代': range(40, 50),
    '50代': range(50, 60),
    '60代': range(60, 70),
    '70代': range(70, 80),
    '80代': range(80, 90),
    '90歳以上': range(90, 120),
}
AGES = {
    year: Choice(f'aged {year}', f'{year}歳')
    for years in AGE_BANDS.values() for year in years
}
# 画面で選んだ Choice から数値の年齢を引き、抽選の重みを決める。
AGE_YEARS = {choice: year for year, choice in AGES.items()}


def age_options(band):
    """年代の設定に対応する、手動選択用の具体的な年齢を返す。"""
    if band == ALL_AGES:
        return list(AGES.values())
    return [AGES[year] for year in AGE_BANDS[band]]


# 国籍は独立した設定。肌の色や目など、外見の候補と結び付けない。
NATIONALITIES = choices('''
Japanese|日本人
Korean|韓国人
Chinese|中国人
Taiwanese|台湾人
British|イギリス人
French|フランス人
German|ドイツ人
Italian|イタリア人
Spanish|スペイン人
American|アメリカ人
Canadian|カナダ人
Australian|オーストラリア人
Indian|インド人
Vietnamese|ベトナム人
Filipino|フィリピン人
Indonesian|インドネシア人
Nepalese|ネパール人
Turkish|トルコ人
Egyptian|エジプト人
Moroccan|モロッコ人
Kenyan|ケニア人
Nigerian|ナイジェリア人
South African|南アフリカ人
Mexican|メキシコ人
Brazilian|ブラジル人
Peruvian|ペルー人
Argentinian|アルゼンチン人
New Zealand|ニュージーランド人
''')

FACE_SHAPES = choices('''
an oval face|卵型の顔
a heart-shaped face with a narrow chin|顎の細いハート型の顔
a round face with full cheeks|頬に丸みのある丸顔
a square face with a broad jaw|顎の幅が広い四角い顔
a long face|面長の顔
a diamond-shaped face with prominent cheekbones|頬骨が目立つひし形の顔
a triangular face with a broad jaw and narrow forehead|顎が広く額が狭い三角形の顔
''')
EYES = choices('''
almond-shaped eyes|アーモンド型の目
large round eyes|丸く大きな目
slightly upturned eyes|目尻がやや上がった目
slightly downturned eyes|目尻がやや下がった目
narrow, elongated eyes|切れ長の目
deep-set eyes|奥まった目
monolid eyes|一重まぶたの目
hooded eyelids|折り目にかぶさるまぶた
''')
EYEBROWS = choices('''
gently arched eyebrows|緩やかなアーチ眉
straight eyebrows|直線的な眉
strongly arched eyebrows|アーチがはっきりした眉
thick eyebrows|太い眉
sparse eyebrows|毛のまばらな眉
eyebrows with slightly different shapes|左右でわずかに形が違う眉
''')
NOSES = choices('''
a straight nose bridge|まっすぐな鼻筋
a small nose with an upturned tip|鼻先が上を向いた小さな鼻
a nose with a rounded tip|先端が丸い鼻
a broad nose bridge|幅のある鼻筋
a nose with a bump along the bridge|鼻筋の途中に盛り上がりがある鼻
a nose with wide nostrils|鼻の穴の幅が広い鼻
''')
MOUTHS = choices('''
full lips with a pronounced cupid's bow|上唇の山がはっきりした厚い唇
thin lips|薄い唇
a small mouth with a full lower lip|下唇が厚い小さな口
a wide mouth|横幅の広い口
an upper lip fuller than the lower lip|上唇が下唇より厚い口
a slightly asymmetrical lip shape|わずかに左右非対称な唇
''')
FACE_FEATURES = [UNSPECIFIED] + choices('''
a small mole below the left eye|左目の下の小さなほくろ
a small mole below the right eye|右目の下の小さなほくろ
a mole near the mouth|口元のほくろ
freckles across the nose|鼻に広がるそばかす
a small scar on one cheek|片方の頬に小さな傷あと
a cleft chin|中央にくぼみのある顎
''')
HEIGHTS = choices('''
noticeably short|かなり背が低い
slightly shorter than average|やや背が低い
of roughly average height|平均的な身長
slightly taller than average|やや長身
noticeably tall|かなり長身
''')
# 身長の設定と独立して組み合わせられるよう、体格は高さを含めずに表す。
BUILDS = choices('''
a lean build|細身の体格
a medium build|中肉の体格
a muscular build|筋肉質な体格
a stocky build|がっしりした体格
a broad-shouldered build|肩幅が広い体格
a round build|丸みのある体格
a narrow-shouldered build|肩幅が狭い体格
''')

BALD = Choice('a completely bald head', '頭髪なし')
THINNING_HAIR = choices('''
short hair with a receding hairline|生え際が後退した短髪
short hair thinning at the crown|頭頂部の毛が少なめの短髪
sparse shoulder-length hair|毛の量が少なめの肩までの髪
''')
HAIRSTYLES = choices('''
a buzz cut|全体を短く刈った髪
short straight hair|短めのストレートヘア
short slightly wavy hair|ゆるく波打つ短めの髪
short tightly curled hair|細かいカールの短髪
a side-parted short haircut|横分けの短髪
a simple bob haircut|シンプルなボブ
shoulder-length straight hair|肩までのストレートヘア
shoulder-length slightly wavy hair|ゆるく波打つ肩までの髪
medium-length layered hair|中くらいのレイヤーヘア
long straight hair|ロングのストレートヘア
long slightly wavy hair|ゆるく波打つロングヘア
a pixie cut|ピクシーカット
a short wolf cut|ショートウルフ
a chin-length blunt bob|顎までの切りっぱなしボブ
a wavy bob with bangs|前髪のあるウェーブボブ
long hair in a high ponytail|高い位置で結んだロングのポニーテール
long hair in a low ponytail|低い位置で結んだロングのポニーテール
long hair in a loose bun|ロングヘアのゆるいお団子
long hair in a single braid|ロングヘアの一本三つ編み
long hair in two braids|ロングヘアの二本三つ編み
shoulder-length hair styled half-up|肩までのハーフアップ
long curly hair|ロングのカーリーヘア
an asymmetrical short haircut|左右非対称のショートヘア
''') + THINNING_HAIR + [BALD]
GRAY_HAIR = choices('''
salt-and-pepper hair color|黒髪に白髪が混じる
gray hair color|グレーの髪色
white hair color|白髪
''')
HAIR_COLORS = choices('''
black hair color|黒髪
dark brown hair color|ダークブラウン
chestnut hair color|栗色
ash brown hair color|アッシュブラウン
copper hair color|カッパー色
honey blonde hair color|ハニーブロンド
platinum blonde hair color|プラチナブロンド
burgundy hair color|バーガンディー
black hair with blue highlights|黒髪に青のハイライト
brown hair with pink highlights|茶髪にピンクのハイライト
''') + GRAY_HAIR
SKIN_TONES = choices('''
a very light skin tone|ごく明るい肌色
a light beige skin tone|明るいベージュの肌色
an olive skin tone|オリーブ系の肌色
a tan skin tone|小麦色の肌
a medium brown skin tone|中くらいのブラウンの肌色
a deep brown skin tone|濃いブラウンの肌色
''')
WRINKLES = choices('''
fine lines around the eyes|目元の細かなしわ
horizontal forehead lines|額の横じわ
deep lines on the forehead and around the eyes|額と目元に深いしわ
''')
SKIN_TEXTURES = [UNSPECIFIED] + choices('''
even skin texture|きめの均一な肌
visible pores on the cheeks|頬の毛穴が見える肌
dry skin texture|乾燥気味の肌
slightly uneven skin texture|わずかに凹凸のある肌
small acne scars on the cheeks|頬に小さなニキビあとがある肌
''') + WRINKLES
NO_VISIBLE_BEARD = Choice('no visible facial hair', '見えるひげなし')
BEARDS = [UNSPECIFIED, NO_VISIBLE_BEARD] + choices('''
a faint mustache|うっすらした口ひげ
short stubble|短い無精ひげ
a closely trimmed mustache|短く整えた口ひげ
a goatee|顎先のひげ
a short full beard|頬から顎にかけて生えた短いひげと口ひげ
a sparse beard along the jaw|顎のラインに沿ったまばらなひげ
''')

EXPRESSIONS = choices('''
a relaxed neutral expression|力の抜けた無表情
a warm closed-mouth smile|口を閉じた温かな笑顔
a bright, open-mouthed smile|口を開いた明るい笑顔
a small, shy smile|はにかんだ微笑み
a thoughtful expression|物思いにふける表情
a curious expression|好奇心のある表情
a calm serious expression|落ち着いた真剣な表情
a playful half-smile|いたずらっぽいほのかな笑み
a slight frown|少し眉をひそめた表情
''')
VIBES = choices('''
a quietly confident presence|静かな自信を感じる雰囲気
a friendly approachable presence|親しみやすい雰囲気
a reserved introspective presence|控えめで内省的な雰囲気
a lively energetic presence|活発でエネルギッシュな雰囲気
a relaxed easygoing presence|おおらかで気取らない雰囲気
a composed intellectual presence|落ち着いて知的な雰囲気
a slightly mysterious presence|少しミステリアスな雰囲気
a brisk, businesslike presence|てきぱきとした実務的な雰囲気
''')
LOCATIONS = choices('''
outside a suburban railway station|郊外の鉄道駅前
on a quiet residential shopping street|静かな住宅街の商店通り
on a narrow urban side street|街中の細い路地
near a neighborhood supermarket|地域のスーパー付近
beside a small public park|小さな公園のそば
on a riverside walking path|川沿いの遊歩道
near a local bus stop|地域のバス停付近
outside a small independent cafe|小さな個人経営カフェの前
near a bookstore entrance|本屋の入口付近
on a seaside promenade|海沿いの遊歩道
in a leafy public garden|緑の多い庭園
in an art gallery lobby|ギャラリーのロビー
inside a quiet cafe|静かなカフェの店内
''')

FULL_BODY = Choice('full-body framing', '全身')
UPPER_BODY = Choice('upper-body framing', '上半身のみ')
FACE_ONLY = Choice('face-only close-up framing', '顔のみ')
FRAMINGS = [FULL_BODY, UPPER_BODY, FACE_ONLY]
RANDOM_FRAMING = 'ランダム'

# 頭だけで伝わるポーズは全構図の候補にする。腕や脚が必要なポーズは、
# その部位が画面に入る構図だけで選べるように、候補をグループ化する。
HEAD_POSES = choices('''
head tilted slightly to one side|首を少しかしげる
head turned slightly to one side|顔を少し横に向ける
chin slightly lowered|顎を少し引く
chin slightly raised|顎を少し上げる
''')
TORSO_POSES = choices('''
arms crossed at chest level|胸の前で腕を組む
one hand resting on the opposite upper arm|片手を反対側の上腕に添える
one shoulder angled forward|片方の肩を前に出す
a hand raised beside the shoulder|肩の横に片手を上げる
''')
LEG_POSES = choices('''
standing with weight shifted onto one leg|立って片足に体重をかける
standing with feet shoulder-width apart|足を肩幅に開いて立つ
standing with one foot slightly forward|片足を少し前に出して立つ
standing with ankles crossed|足首を交差させて立つ
''')
POSES = HEAD_POSES + TORSO_POSES + LEG_POSES

# 服装は上下を一組として表示・抽選する。同じ組を上半身で描写するときに
# 下衣を省けるよう、手動選択用の全体と、上衣だけの翻訳ペアを対応付ける。
OUTFIT_TOPS = {}
for top, bottom in [
    (Choice('a plain T-shirt', '無地のTシャツ'), Choice('jeans', 'ジーンズ')),
    (Choice('a button-up shirt under a cardigan', 'ボタン付きシャツとカーディガン'),
     Choice('straight-leg trousers', 'ストレートパンツ')),
    (Choice('a hooded sweatshirt', 'パーカー'), Choice('chinos', 'チノパン')),
    (Choice('a striped long-sleeved shirt', 'ボーダーの長袖シャツ'),
     Choice('wide-leg trousers', 'ワイドパンツ')),
    (Choice('a turtleneck sweater', 'タートルネックのセーター'),
     Choice('corduroy trousers', 'コーデュロイパンツ')),
    (Choice('a denim jacket over a plain T-shirt', '無地のTシャツとデニムジャケット'),
     Choice('black trousers', '黒いパンツ')),
    (Choice('a linen shirt', 'リネンのシャツ'), Choice('pleated trousers', 'タック入りのパンツ')),
    (Choice('a crew-neck sweater', '丸首のセーター'), Choice('a long skirt', 'ロングスカート')),
    (Choice('a bomber jacket over a plain shirt', '無地のシャツとボンバージャケット'),
     Choice('cargo trousers', 'カーゴパンツ')),
    (Choice('a polo shirt', 'ポロシャツ'), Choice('knee-length shorts', '膝丈のショートパンツ')),
]:
    outfit = Choice(f'wearing {top.en} and {bottom.en}', f'{top.ja}／{bottom.ja}')
    OUTFIT_TOPS[outfit] = Choice(f'wearing {top.en}', top.ja)
OUTFITS = list(OUTFIT_TOPS)

# 表情は初期状態から出力に含める。場所・ポーズ・服装は必要に応じてオンにする。
DEFAULT_ENABLED = {'expression': True, 'location': False, 'pose': False, 'outfit': False}
IMAGE_ROWS = [
    ('pose', 'ポーズ', POSES),
    ('outfit', '服装', OUTFITS),
]

# 一つの定義をGUIと出力の両方から使い、画面に加えた項目の出力漏れを防ぐ。
# 各行は「内部キー、日本語ラベル、候補」の順。場所と画像向け設定は別に定義する。
SECTIONS = [
    ('基本', [
        ('nationality', '国籍', NATIONALITIES),
        ('gender', '性別', GENDERS),
        ('age', '年齢', age_options(ALL_AGES)),
        ('expression', '表情', EXPRESSIONS),
        ('vibe', '雰囲気', VIBES),
    ]),
    ('顔', [
        ('face', '輪郭', FACE_SHAPES),
        ('eyes', '目', EYES),
        ('brows', '眉', EYEBROWS),
        ('nose', '鼻', NOSES),
        ('mouth', '口', MOUTHS),
        ('mark', '顔の特徴', FACE_FEATURES),
        ('beard', 'ひげ', BEARDS),
    ]),
    ('髪・体格・肌', [
        ('hair', '髪型', HAIRSTYLES),
        ('hair_color', '髪色', HAIR_COLORS),
        ('height', '身長', HEIGHTS),
        ('build', '体格', BUILDS),
        ('skin_tone', '肌の色', SKIN_TONES),
        ('skin_texture', '肌の質感', SKIN_TEXTURES),
    ]),
]
OPTIONS = {key: options for _, rows in SECTIONS for key, _, options in rows}
OPTIONS['location'] = LOCATIONS
OPTIONS['framing'] = FRAMINGS
OPTIONS.update({key: options for key, _, options in IMAGE_ROWS})


def field_is_active(key, selected, enabled):
    """画面・抽選・出力で同じ条件を使い、適用外の値は選択データに保持する。"""
    if not enabled.get(key, DEFAULT_ENABLED.get(key, True)):
        return False
    if key == 'hair_color':
        return selected['hair'] != BALD
    if key == 'outfit':
        return selected['framing'] != FACE_ONLY
    return True


def pose_options(framing):
    """構図で見える部位から、選択可能なポーズを絞り込む。"""
    if framing == FACE_ONLY:
        return HEAD_POSES
    if framing == UPPER_BODY:
        return HEAD_POSES + TORSO_POSES
    return POSES


def draw_age(band, previous=None):
    """「全年代」なら9区分から均等に選び、次に区分内の年齢を均等に選ぶ。

    個別の「変更」では、選ばれた区分の候補から現在の年齢を除く。
    """
    if band == ALL_AGES:
        band = random.choice(list(AGE_BANDS))
    options = [AGES[year] for year in AGE_BANDS[band] if AGES[year] != previous]
    return random.choice(options)


def choice_weights(key, selected):
    """抽選頻度だけを調整する。手動選択と固定値には全候補を使える。"""
    # 重みは候補同士の比率。重み3の候補は、同じ抽選で重み1の候補の
    # 3倍の確率で選ばれる。候補と重みは同じ順で random.choices に渡す。
    # ひげにも共通の候補を使い、見えるひげが出る頻度を性別に応じて変える。
    # 国籍と外見の対応付けは持たず、ほかの項目は性別に依存しない。
    if key == 'beard':
        no_beard_weights = {UNSPECIFIED: 85, NO_VISIBLE_BEARD: 10}
        if selected['gender'] == MAN:
            no_beard_weights = {UNSPECIFIED: 7, NO_VISIBLE_BEARD: 4}
        return [no_beard_weights.get(item, 1) for item in BEARDS]
    if key == 'mark':
        return [5 if item == UNSPECIFIED else 1 for item in FACE_FEATURES]

    age_related = {'hair': THINNING_HAIR, 'hair_color': GRAY_HAIR,
                   'skin_texture': WRINKLES}
    if key in age_related:
        # 白髪、薄毛、しわは全年代に残す。年代別の重みは特徴の出やすさの
        # 調整であり、年齢を変更しただけで現在の特徴を書き換えない。
        year = AGE_YEARS[selected['age']]
        weight = 0.25 if year < 40 else 1.0 if year < 60 else 3.0
        return [weight if item in age_related[key] else 1.0 for item in OPTIONS[key]]
    return [1] * len(OPTIONS[key])


def randomize_selection(selected, keys, *, locked=(), age_band=ALL_AGES,
                        enabled=None, different=False):
    """指定されたキーのうち、有効で固定されていない項目を引き直す。

    選択は「項目のキー → Choice」の辞書で受け取り、元の辞書を残して
    結果を返す。different=True は個別変更で現在値を抽選から外す指定。
    """
    enabled = enabled or DEFAULT_ENABLED
    result = selected.copy()
    # 先に性別・年齢・髪型を決め、その結果に基づいてひげ・年齢関連の
    # 特徴・髪色を抽選する。構図も先に決め、ポーズと服装の抽選に反映する。
    first = ('gender', 'age', 'hair', 'framing')
    requested = [key for key in first if key in keys]
    requested += [key for key in keys if key not in first]
    for key in requested:
        if key in locked or not field_is_active(key, result, enabled):
            continue
        previous = result.get(key) if different else None
        if key == 'age':
            result[key] = draw_age(age_band, previous)
            continue
        if key == 'pose':
            options = pose_options(result['framing'])
            result[key] = random.choice([item for item in options if item != previous])
            continue
        # 候補と重みを対にしてから現在値を除くと、対応する重みも同時に外れる。
        pool = [(item, weight) for item, weight in zip(OPTIONS[key], choice_weights(key, result))
                if item != previous]
        items, weights = zip(*pool)
        result[key] = random.choices(items, weights=weights)[0]

    # 構図だけを変更した場合も、固定されていないポーズは必要に応じて選び直す。
    # 固定された姿勢は保持し、構図に収まらない間だけ出力側で省く。
    if 'pose' not in locked and field_is_active('pose', result, enabled):
        options = pose_options(result['framing'])
        if result['pose'] not in options:
            result['pose'] = random.choice(options)
    return result


def build_prompts(selected, enabled=None):
    """一つの選択内容から英語プロンプトと日本語説明を同時に組み立てる。"""
    enabled = enabled or DEFAULT_ENABLED
    nationality, gender, age = (selected[key] for key in ('nationality', 'gender', 'age'))
    # 属性として区切ると、国籍の英語表記を文中の語形に合わせて変換せずに済む。
    en = [f'A fictional adult {gender.en}, {age.en}, nationality: {nationality.en}']
    ja = [f'架空の成人{gender.ja}／{age.ja}／{nationality.ja}']

    # 同じループで両言語に反映する。頭髪がないときは髪型欄の「頭髪なし」
    # だけを伝え、保持している髪色は両方の出力から省く。
    for _, rows in SECTIONS:
        for key, label, _ in rows:
            if key in ('nationality', 'gender', 'age'):
                continue
            if field_is_active(key, selected, enabled):
                item = selected[key]
                if item.en:
                    en.append(item.en)
                ja.append(f'{label}：{item.ja}')

    if field_is_active('location', selected, enabled):
        location = selected['location']
        en.append(location.en)
        ja.append(f'場所：{location.ja}')
    else:
        ja.append('場所：指定なし')

    # ランダムという設定名ではなく、実際に決まった構図を出力する。
    framing = selected['framing']
    if framing != UNSPECIFIED:
        en.append(framing.en)
        ja.append(f'構図：{framing.ja}')
    for key, label, _ in IMAGE_ROWS:
        if not field_is_active(key, selected, enabled):
            continue
        item = selected[key]
        if key == 'pose' and item not in pose_options(framing):
            continue
        if key == 'outfit' and framing == UPPER_BODY:
            item = OUTFIT_TOPS[item]
        en.append(item.en)
        ja.append(f'{label}：{item.ja}')

    # 英語は画像生成に貼り付けやすい一続きの記述、日本語は項目ごとの行にする。
    return ', '.join(en) + '.', '\n'.join(ja)


def format_saved_text(english, japanese):
    """コピーする本文と同じ内容を、見出し付きの1ファイルにまとめる。"""
    return f'【英語プロンプト】\n{english}\n\n【日本語説明】\n{japanese}\n'


class PromptField:
    """設定行の候補、現在値、固定状態を管理する。抽選は画面の外で行う。"""

    def __init__(self, parent, row, label, options, on_change, on_randomize,
                 initial=None, on_lock=None, enabled=None):
        # コンボボックスに表示する日本語と固定のチェック状態を Tk 変数で共有する。
        # 抽選・出力で使う Choice は、表示名から候補辞書を引いて取得する。
        self.var = tk.StringVar(master=parent, value=(initial or options[0]).ja)
        self.locked = tk.BooleanVar(master=parent, value=False)
        self.active = True
        self.on_lock = on_lock
        if enabled is None:
            caption = ttk.Label(parent, text=label)
        else:
            caption = ttk.Checkbutton(parent, text=label, variable=enabled, command=on_change)
        caption.grid(row=row, column=0, sticky='w', padx=(0, 6), pady=5)
        self.combo = ttk.Combobox(parent, state='readonly', textvariable=self.var, width=22)
        self.combo.grid(row=row, column=1, sticky='ew')
        self.choices_by_label = {item.ja: item for item in options}
        self.set_options(options)
        # ユーザーの選択イベントだけを受ける。抽選による StringVar の更新では
        # このイベントが発生しないので、一括操作で出力を何度も更新せずに済む。
        self.combo.bind('<<ComboboxSelected>>', lambda event: on_change())
        self.lock = ttk.Checkbutton(parent, text='固定', variable=self.locked,
                                    command=self.toggle_lock)
        self.lock.grid(row=row, column=2, padx=(5, 2))
        self.button = ttk.Button(parent, text='変更', width=5, command=on_randomize)
        self.button.grid(row=row, column=3, padx=(2, 0))

    def set_options(self, options):
        # メニューだけを絞り、元の候補辞書は保持する。構図に合わない固定ポーズも、
        # メニューにない間に現在値を読み出せる。
        self.combo.configure(values=[item.ja for item in options])

    def get_choice(self):
        """画面で選ばれている日本語表示に対応する Choice を返す。"""
        return self.choices_by_label[self.var.get()]

    def set_active(self, active):
        """適用外の項目は操作を休止する。設定値と固定チェックはそのまま残す。"""
        self.active = active
        self.combo.configure(state='readonly' if active else 'disabled')
        self.lock.configure(state='normal' if active else 'disabled')
        self.sync_lock()

    def sync_lock(self):
        # 固定は抽選に対する指定。利用者は固定中でも候補を直接選択できる。
        self.button.configure(state='normal' if self.active and not self.locked.get()
                              else 'disabled')

    def toggle_lock(self):
        """チェックボックス操作後に、変更ボタンと関連する設定欄を更新する。"""
        self.sync_lock()
        if self.on_lock:
            self.on_lock()


class StrangerGeneratorApp:
    """左の設定タブと右の出力を結び付ける。"""

    def __init__(self, root):
        self.root = root
        root.title(f'{APP_NAME} {VERSION}')
        base = ttk.Frame(root, padding=10)
        base.pack(fill='both', expand=True)

        # 操作ボタンをタブの外に置き、どの設定を表示していても使えるようにする。
        toolbar = ttk.Frame(base)
        toolbar.pack(fill='x', pady=(0, 8))
        ttk.Button(toolbar, text='全変更（固定を除く）',
                   command=self.generate_all).pack(side='left', padx=(0, 6))
        ttk.Button(toolbar, text='すべての固定を解除',
                   command=self.unlock_all).pack(side='left', padx=(0, 6))
        ttk.Button(toolbar, text='英語＋日本語を保存',
                   command=self.save_text).pack(side='left')

        # ステータスを先に下端へ確保。出力欄の高さが縮んでもボタンは収まる。
        self.status = tk.StringVar(master=root)
        ttk.Label(base, textvariable=self.status).pack(side='bottom', anchor='w', pady=(6, 0))
        body = ttk.Frame(base)
        body.pack(fill='both', expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        tabs = ttk.Notebook(body)
        tabs.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        self.fields = {}
        self.age_band = tk.StringVar(master=root, value=ALL_AGES)
        self.enabled_vars = {key: tk.BooleanVar(master=root, value=value)
                             for key, value in DEFAULT_ENABLED.items()}
        self.framing_mode = tk.StringVar(master=root, value=UNSPECIFIED.ja)
        self.framing = UNSPECIFIED
        for title, rows in SECTIONS:
            panel = self.add_tab(tabs, title)
            row = 0
            for key, label, options in rows:
                if key == 'age':
                    self.add_age_band(panel, row)
                    row += 1
                self.add_field(panel, row, key, label, options,
                               enabled=self.enabled_vars.get(key))
                row += 1
            # デフォルト引数に今のキーを渡し、押したタブに対応する項目だけを更新。
            keys = [item[0] for item in rows]
            ttk.Button(panel, text='このタブをまとめて変更',
                       command=lambda keys=keys: self.randomize_keys(keys)).grid(
                           row=row, column=0, columnspan=4, sticky='ew', pady=(9, 0))

        place_panel = self.add_tab(tabs, '場所（任意）')
        ttk.Checkbutton(place_panel, text='場所を指定する', variable=self.enabled_vars['location'],
                        command=self.selection_changed).grid(
                            row=0, column=0, columnspan=4, sticky='w', pady=(0, 6))
        self.add_field(place_panel, 1, 'location', '場所', LOCATIONS,
                       initial=random.choice(LOCATIONS))
        self.add_image_tab(tabs)

        output = ttk.Frame(body)
        output.grid(row=0, column=1, sticky='nsew')
        output.columnconfigure(0, weight=1)
        self.texts = []
        for index, label in enumerate(('英語プロンプト', '日本語説明')):
            row = index * 3
            output.rowconfigure(row + 1, weight=1)
            ttk.Label(output, text=label, font=('', 11, 'bold')).grid(
                row=row, column=0, sticky='w')
            widget = ScrolledText(output, wrap='word', width=30, height=2, font=('', 10))
            widget.grid(row=row + 1, column=0, sticky='nsew', pady=(4, 5))
            self.texts.append(widget)
            ttk.Button(output, text=f'{label}をコピー',
                       command=lambda i=index: self.copy_text(i)).grid(
                           row=row + 2, column=0, sticky='ew', pady=(0, 6))
        self.generate_all()
        self.status.set('準備できました')

        # Tk がウィジェットの要求サイズを計算してから最小サイズを決める。
        # 拡大表示でフォントや行が大きくなっても、タブ下のボタンを表示できる。
        root.update_idletasks()
        min_width = max(800, root.winfo_reqwidth())
        min_height = max(460, root.winfo_reqheight())
        root.minsize(min_width, min_height)
        width = max(min_width, min(1060, root.winfo_screenwidth() - 40))
        height = max(min_height, min(640, root.winfo_screenheight() - 90))
        root.geometry(f'{width}x{height}')

    def add_tab(self, tabs, title):
        panel = ttk.Frame(tabs, padding=8)
        tabs.add(panel, text=title)
        panel.columnconfigure(1, weight=1)
        return panel

    def add_image_tab(self, tabs):
        panel = self.add_tab(tabs, '画像向け（任意）')
        ttk.Label(panel, text='構図').grid(row=0, column=0, sticky='w', pady=5)
        # 構図の選び方と、実際に出力する構図を別に保存する。手動の構図は
        # 全変更でも保持し、「ランダム」だけを抽選の対象にする。
        combo = ttk.Combobox(panel, state='readonly', textvariable=self.framing_mode, width=22,
                             values=[UNSPECIFIED.ja, *(item.ja for item in FRAMINGS),
                                     RANDOM_FRAMING])
        combo.grid(row=0, column=1, sticky='ew')
        combo.bind('<<ComboboxSelected>>', self.change_framing_mode)
        self.framing_button = ttk.Button(
            panel, text='変更', width=5,
            command=lambda: self.randomize_keys(['framing'], different=True))
        self.framing_button.grid(row=0, column=3, padx=(2, 0))
        self.framing_result = ttk.Label(panel)
        self.framing_result.grid(row=1, column=1, sticky='w')
        for row, (key, label, options) in enumerate(IMAGE_ROWS, start=2):
            self.add_field(panel, row, key, label, options, enabled=self.enabled_vars[key],
                           initial=random.choice(options))
        self.image_note = ttk.Label(panel, wraplength=300)
        self.image_note.grid(row=4, column=0, columnspan=4, sticky='w', pady=(6, 0))
        ttk.Button(panel, text='このタブをまとめて変更', command=lambda: self.randomize_keys(
            ['framing', 'pose', 'outfit'])).grid(
                row=5, column=0, columnspan=4, sticky='ew', pady=(9, 0))

    def change_framing_mode(self, _event):
        mode = self.framing_mode.get()
        if mode == RANDOM_FRAMING:
            self.randomize_keys(['framing'], different=True)
        else:
            self.framing = next(item for item in [UNSPECIFIED, *FRAMINGS] if item.ja == mode)
            self.selection_changed()

    def add_age_band(self, panel, row):
        ttk.Label(panel, text='抽選年代').grid(row=row, column=0, sticky='w', pady=5)
        self.band_combo = ttk.Combobox(panel, state='readonly', textvariable=self.age_band,
                                       values=[ALL_AGES, *AGE_BANDS], width=22)
        self.band_combo.grid(row=row, column=1, sticky='ew')
        self.band_combo.bind('<<ComboboxSelected>>', self.change_age_band)

    def add_field(self, panel, row, key, label, options, initial=None, enabled=None):
        lock_handlers = {'age': self.sync_age_lock, 'pose': self.selection_changed}
        self.fields[key] = PromptField(
            panel, row, label, options, self.selection_changed,
            lambda: self.randomize_keys([key], different=True), initial=initial,
            on_lock=lock_handlers.get(key), enabled=enabled)

    def sync_age_lock(self):
        # 固定した年齢と抽選年代が食い違わないよう、固定中は年代を変更できない。
        self.band_combo.configure(state='disabled' if self.fields['age'].locked.get()
                                  else 'readonly')

    def change_age_band(self, _event):
        """現在の年齢が新しい年代に含まれなければ、そこから引き直す。"""
        field = self.fields['age']
        current = field.get_choice()
        band = self.age_band.get()
        options = age_options(band)
        field.set_options(options)
        field.var.set((current if current in options else draw_age(band)).ja)
        self.selection_changed()

    def current_selection(self):
        """GUI各行の現在値と実際の構図を、抽選と出力に渡す辞書にまとめる。"""
        selected = {key: field.get_choice() for key, field in self.fields.items()}
        selected['framing'] = self.framing
        return selected

    def randomize_keys(self, keys, *, different=False):
        """個別・カテゴリ・全変更で同じ処理を使い、最後に出力を一度だけ更新する。"""
        before = self.current_selection()
        locked = {key for key, field in self.fields.items() if field.locked.get()}
        if self.framing_mode.get() != RANDOM_FRAMING:
            locked.add('framing')
        enabled = {key: var.get() for key, var in self.enabled_vars.items()}
        selected = randomize_selection(
            before, keys, locked=locked, age_band=self.age_band.get(),
            enabled=enabled, different=different)
        self.framing = selected['framing']
        for key, field in self.fields.items():
            if selected[key] != before[key]:
                field.var.set(selected[key].ja)
        self.refresh_output(selected, enabled)
        count = sum(selected[key] != before[key] for key in selected)
        self.status.set(f'{count}項目を変更しました')

    def generate_all(self):
        self.randomize_keys(list(self.fields) + ['framing'])

    def unlock_all(self):
        for field in self.fields.values():
            field.locked.set(False)
            field.sync_lock()
        self.sync_age_lock()
        self.randomize_keys([])
        self.status.set('すべての固定を解除しました')

    def selection_changed(self):
        # 抽選対象が空でも、構図やON／OFFに合わせてポーズの整合と出力を更新する。
        self.randomize_keys([])
        self.status.set('現在の選択を反映しました')

    def refresh_output(self, selected, enabled):
        """現在値に合わせ、入力欄の有効状態、案内文、出力欄を更新する。"""
        for key in (*self.enabled_vars, 'hair_color'):
            self.fields[key].set_active(field_is_active(key, selected, enabled))

        framing = selected['framing']
        poses = pose_options(framing)
        self.fields['pose'].set_options(poses)
        is_random = self.framing_mode.get() == RANDOM_FRAMING
        self.framing_button.configure(state='normal' if is_random else 'disabled')
        self.framing_result.configure(text=f'現在：{framing.ja}' if is_random else '')
        notes = []
        if enabled['pose'] and selected['pose'] not in poses:
            notes.append('固定したポーズは現在の構図では出力しません。')
        if enabled['outfit'] and framing == FACE_ONLY:
            notes.append('顔のみの構図では服装を出力しません。')
        self.image_note.configure(text='\n'.join(notes))

        for widget, content in zip(self.texts, build_prompts(selected, enabled)):
            # 読み取り専用にして、コピー・保存する内容を常に設定値と一致させる。
            widget.configure(state='normal')
            widget.delete('1.0', tk.END)
            widget.insert('1.0', content)
            widget.configure(state='disabled')

    def copy_text(self, index):
        """指定の出力欄を、Tk が末尾に付ける改行を除いてコピーする。"""
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.texts[index].get('1.0', 'end-1c'))
            label = ('英語プロンプト', '日本語説明')[index]
            self.status.set(f'{label}をコピーしました')
        except tk.TclError:
            self.status.set('コピーできませんでした')
            messagebox.showerror('コピーできませんでした',
                                 'クリップボードを利用できません。もう一度お試しください。',
                                 parent=self.root)

    def save_text(self):
        """保存先を選んでもらい、表示中の両言語を UTF-8 で書き出す。"""
        try:
            path = filedialog.asksaveasfilename(
                parent=self.root, title='英語と日本語を保存',
                defaultextension='.txt', initialfile='character_prompt.txt',
                filetypes=[('テキストファイル', '*.txt')])
            if not path:
                return  # キャンセルされたときはファイルを開かない。
            english, japanese = (widget.get('1.0', 'end-1c') for widget in self.texts)
            # UTF-8なら日本語も同じファイルに保存できる。withを抜けると、
            # 書き込みエラーの場合もファイルが閉じられる。
            with open(path, 'w', encoding='utf-8') as stream:
                stream.write(format_saved_text(english, japanese))
            self.status.set('英語プロンプトと日本語説明を保存しました')
        except (OSError, tk.TclError) as exc:
            self.status.set('保存できませんでした')
            messagebox.showerror('保存できませんでした', str(exc), parent=self.root)


def main():
    """ウィンドウを開き、Tk のイベントループでユーザーの操作を受け付ける。"""
    root = tk.Tk()
    style = ttk.Style(root)
    if 'clam' in style.theme_names():
        style.theme_use('clam')
    StrangerGeneratorApp(root)
    root.mainloop()


# テストで import したときは画面を開かず、候補や抽選・出力の関数だけを利用できる。
if __name__ == '__main__':
    main()
