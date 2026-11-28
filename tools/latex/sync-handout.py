"""Lay out the complete Chapter 12–14 handouts as Beamer frames."""
from argparse import ArgumentParser
from dataclasses import dataclass
from difflib import unified_diff
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile


PROJECT = Path(__file__).resolve().parents[2]
HANDOUT = PROJECT / "tex" / "金融经济学_王江"
FRAMES = PROJECT / "build" / "Beamer" / "第12—14讲_均值方差偏好_CAPM与APT" / "frames"


@dataclass(frozen=True)
class Chapter:
    number: int
    name: str
    label: str
    title: str

    def read(self):
        source = (HANDOUT / f"{self.number}_{self.name}.tex").read_text()
        exercises = (HANDOUT / f"{self.number}_{self.name}_习题.tex").read_text()
        preamble, body = source.split("\\ifdefined\\WJHandoutKnowledge\n", 1)
        body, end = body.rsplit("\n\\WJChapterExercises\n", 1)
        body = body.rstrip()
        if not body.endswith("\n\\fi"):
            raise ValueError(f"Unexpected Chapter {self.number} body ending")
        body = body.removesuffix("\n\\fi")
        if end.splitlines() != [
            f"\\input{{tex/金融经济学_王江/{self.number}_{self.name}_习题.tex}}",
            r"\endgroup",
        ]:
            raise ValueError(f"Unexpected Chapter {self.number} footer")
        declarations = [
            line for line in preamble.splitlines()
            if re.match(r"^\\(?:newcounter|newcommand|renewcommand)\{\\?(?:WJ|thewj|wj)", line)
        ]
        return declarations, body, exercises

    @property
    def review_section(self):
        return (
            r"\section[小结与练习]{本讲小结与课后习题}"
            + rf"\label{{sec:wj-{self.label}-review}}"
        )

    @property
    def output(self):
        return FRAMES / f"chapter{self.number}-full.tex"


CHAPTERS = (
    Chapter(12, "均值方差偏好", "twelve", "在均值--方差偏好下的投资组合选择"),
    Chapter(13, "CAPM", "thirteen", "资本资产定价模型"),
    Chapter(14, "APT", "fourteen", "套利定价理论"),
)
HEADING = re.compile(
    r"^\\(?P<kind>section|subsection|subsubsection)(?P<star>\*)?\{(?P<title>[^{}]+)\}(?P<label>\\label\{[^{}]+\})?$"
)
EXERCISE = re.compile(r"^\\WJ(?:Twelve|Thirteen|Fourteen)Exercise\{exer:wj-\w+-(\d+)\}")
EXERCISE_WRAPPERS = {
    r"\begin{problem}",
    r"\end{problem}",
    r"\par\noindent\begin{minipage}{\linewidth}",
    r"\end{minipage}\par",
}
SLIDE_WRAPPERS = {
    r"\end{frame}",
    r"\framebreak",
    r"\tcbset{break at=.72\textheight/.72\textheight/.72\textheight/.72\textheight}",
    r"\subsection{课后习题}",
}
SHORT_SECTIONS = {
    "均值--方差表述与二次效用": "二次效用",
    "联合正态支付下的均值--方差效用": "联合正态支付",
    "组合收益率的均值与方差": "组合均值与方差",
    "给定目标收益率的最小方差组合": "最小方差组合",
    "两基金分离与权重空间的直线": "两基金分离",
    "前沿形状、有效前沿与全局最小方差组合": "前沿形状与 MVP",
    "零协方差组合与零贝塔关系": "零协方差与零贝塔",
    "风险证券和切点组合之间的关系": "切点贝塔关系",
    "CARA 效用与联合正态支付": "CARA 与正态支付",
    "零贝塔组合的位置与 MVP 情形": "零贝塔与 MVP",
    "从证券支付到收益率的换算": "支付与收益率",
    "均值--方差前沿组合": "前沿组合",
    "均值--方差前沿组合的性质": "前沿性质",
    "存在无风险资产的情形": "无风险资产",
    "CAPM给出的资产定价关系": "贝塔定价",
    "不存在无风险资产的CAPM": "零贝塔 CAPM",
    "作为均衡结果的CAPM": "均衡推导",
    "资产收益风险的因子模型": "因子模型",
    "精确因子模型和套利定价理论": "精确 APT",
    "极限套利和APT": "极限套利",
    "作为均衡结果的APT": "均衡 APT",
}
# Figure labels survive handout heading and numbering changes.
FIGURE_TITLES = {
    "fig:wj-twelve-utility-surface": "均值与标准差的效用曲面",
    "fig:wj-twelve-projection": "正交投影与行列式",
    "fig:wj-twelve-basis-mapping": "基准基金在两个平面的对应",
    "fig:wj-twelve-two-target-minima": "目标均值下的最小方差与基准基金",
    "fig:wj-twelve-two-fund-cases": "两基金分离与个人最优配置",
    "fig:wj-twelve-arbitrary-mvp-mixing": "任意组合与 MVP 混合",
    "fig:wj-twelve-1": "收益率--标准差平面中的均值--方差前沿",
    "fig:wj-twelve-2": "候选射线与最大 Sharpe 比",
    "fig:wj-twelve-cml-allocation": "资本市场线、切点组合与配置方向",
}
ENVIRONMENT = re.compile(r"\\(?P<action>begin|end)\{(?P<name>[^{}]+)\}")
FIGURE_START = re.compile(r"\\WJ\w*FigureStart\{([^{}]+)\}")
FIGURE_INPUT = re.compile(r"\\WJInputFigure(?:\[[^\]]+\])?\{([^{}]+)\}")
FIGURE_WRAPPERS = {r"\WJSlideFigureBegin", r"\WJSlideFigureEnd"}
CH12_LAYOUT_WRAPPERS = {
    r"\WJSlideKeepBegin", r"\WJSlideKeepEnd", r"\WJSlideTightSpacing",
    r"\WJSlideFigureWithTextBegin", r"\WJSlideFigureWithTextEnd",
}
OUTSIDE_HYPERLINKS = {"wj-six-certainty-equivalent"}



def prose_weight(lines):
    """Size check for the short, visually reviewed figure introductions."""
    text = re.sub(r"\\[a-zA-Z]+", "", "\n".join(lines))
    return len(re.findall(r"[\u4e00-\u9fff]", text)) + 2 * len(re.findall(r"[a-zA-Z]+", text))


def ch12_visible(line):
    return bool(line.strip()) and not line.lstrip().startswith(
        ("%", r"\Needspace", r"\addcontentsline", r"\label", r"\phantomsection")
    )


def ch12_figure_intro(lines):
    """Keep a short adjacent explanation with its figure, preserving source order."""
    end = len(lines)
    while end and not lines[end - 1].strip():
        end -= 1
    start = end
    while start and lines[start - 1].strip():
        start -= 1
    paragraph = lines[start:end]
    if not paragraph or any(re.search(r"\\(?:begin|end)\{|\\\[|\\\]", line) for line in paragraph):
        return lines, []
    if prose_weight(paragraph) <= 150:
        remaining = lines[:start]
        if prose_weight(remaining) <= 130 and not any(
            re.search(r"\\(?:begin|end)\{|\\\[|\\\]", line) for line in remaining
        ):
            return [], lines
        return lines[:start], lines[start:]
    return lines, []


def ch12_keep_boxes(lines):
    """Keep short statements intact; long proofs and background boxes may continue."""
    index = 0
    while index < len(lines):
        if lines[index].startswith(r"\begin{tcolorbox}"):
            depth = 0
            end = index
            while end < len(lines):
                for env in ENVIRONMENT.finditer(lines[end].split("%", 1)[0]):
                    if env["name"] == "tcolorbox":
                        depth += 1 if env["action"] == "begin" else -1
                end += 1
                if not depth:
                    break
            block = lines[index:end]
            text = "\n".join(block)
            if r"\label{res:wj-twelve-mvp}" in text:
                while end < len(lines) and not lines[end].strip():
                    end += 1
                if end < len(lines) and lines[end].startswith("直接对权重求解时"):
                    end += 1
                block = lines[index:end]
            theorem_with_proof = r"\WJTwelveTheorem{thm:wj-twelve-4}" in text
            if theorem_with_proof:
                while end < len(lines):
                    end += 1
                    if lines[end - 1] == r"\end{solution}":
                        break
                block = lines[index:end]
            keep = (
                "knowledge" in block[0] and prose_weight(block) <= 110
                and text.count(r"\\") <= 2 and len(text) < 1000
                and not any(token in text for token in (r"\begin{solution}", r"\begin{tabular", r"\WJInputFigure"))
            ) or theorem_with_proof
            if keep:
                yield r"\WJSlideKeepBegin"
            yield from block
            if keep:
                yield r"\WJSlideKeepEnd"
            index = end
        else:
            yield lines[index]
            index += 1


def chapter_frames(chapter, body):
    """Replace document-level headings with frame boundaries."""
    title = chapter.title
    lines = []
    body_lines = body.splitlines()
    for index, line in enumerate(body_lines):
        heading = HEADING.fullmatch(line)
        if heading:
            yield title, lines
            title = heading["title"]
            short = SHORT_SECTIONS.get(title)
            # Beamer's starred headings accept only the mandatory title.
            option = f"[{short}]" if short and not heading["star"] else ""
            lines = [f'\\{heading["kind"]}{heading["star"] or ""}{option}{{{title}}}{heading["label"] or ""}']
        elif line == r"\WJChapterSummary":
            yield title, lines
            title, lines = "本讲小结", [chapter.review_section]
        elif line == r"\begin{tcolorbox}[knowledge,breakable=false,title={参考文献与本章贡献}]":
            yield title, lines
            title, lines = "本讲参考文献", [line]
        elif line == r"\begin{tcolorbox}[knowledge,title={两基金分离的配置示例}]":
            yield title, lines
            title, lines = "两基金分离的配置示例", [line]
        elif line.startswith(r"\begin{solution}[label-content={},label-indentation=false"):
            combine_intro = chapter.number == 12 and title == "补充证明" and prose_weight(lines) < 180
            if not combine_intro:
                yield title, lines
            box_title = body_lines[index + 1]
            theorem = re.search(r"thm:wj-twelve-(\d+)", box_title)
            if theorem is None:
                raise ValueError("Supplementary proof missing its theorem reference")
            item = re.search(r"第 \([^)]+\) 项", box_title)
            detail = item[0] + "的补充证明" if item else "从 MVP 出发的补充证明"
            title, lines = f"定理 12.{theorem[1]} {detail}", [*lines, line] if combine_intro else [line]
        elif chapter.number == 12 and line.startswith(r"\begin{solution}[label-content={方法三（拉格朗日法）}"):
            yield title, lines
            title, lines = "全局 MVP：拉格朗日法与结论", [line]
        else:
            lines.append(line)
    yield title, lines


def exercise_frames(chapter, source):
    """Keep each full question and solution in a separate group of frames."""
    lines = []
    number = None
    title = "课后习题"
    for line in source.splitlines():
        if line == r"\begin{problem}":
            if number is not None:
                yield title, lines
                lines = []
            title = None
        elif match := EXERCISE.match(line):
            number = match[1]
            title = f"练习 {chapter.number}.{number}"
            lines.append(line)
        elif line == r"\end{problem}":
            if title != f"练习 {chapter.number}.{number}":
                raise ValueError("Exercise question missing its number")
            # Data-rich questions keep a question page. Short questions retain
            # the start of their solution, or the student's writing space.
            if chapter.number != 12 or number in {"1", "4"}:
                yield title, lines
                lines = []
                title = f"练习 {chapter.number}.{number} 解答"
        elif line not in EXERCISE_WRAPPERS:
            lines.append(line)
    yield title, lines


def render_frame(title, lines, chapter_number=None):
    def emit(frame_title, frame_lines, **options):
        yield from slide(frame_title, frame_lines, chapter_number=chapter_number, **options)
    # Move only sectioning commands outside the frame. The body stays verbatim.
    if lines and lines[0].startswith((r"\section", r"\subsection", r"\subsubsection")):
        heading, *lines = lines
        kind = re.match(r"\\(section|subsection|subsubsection)", heading)[1]
        option = f"[{kind}]" if kind != "section" else ""
        heading = heading.replace(r"\label{", rf"\WJSectionLabel{option}{{")
        yield heading
    lines = list(lines)
    while lines and not lines[-1].strip():
        lines.pop()
    if not any(line.strip() and not line.lstrip().startswith("%") for line in lines):
        yield from lines
        return
    if chapter_number == 12 and not any(ch12_visible(line) for line in lines):
        yield from lines
        return
    if title == "本讲参考文献":
        yield from emit(title, [r"\WJSlideFigureBegin", *lines, r"\WJSlideFigureEnd"])
        return
    if chapter_number == 12 and title == "本讲小结":
        yield from emit(title, [r"\WJSlideKeepBegin", *lines, r"\WJSlideKeepEnd"], centered=True)
        return
    # Split only complete top-level figure blocks, never an enclosing proof or box.
    # Source lines remain verbatim, including minipages, captions and labels.
    stack = []
    pending = []
    index = 0
    while index < len(lines):
        line = lines[index]
        opening = ENVIRONMENT.search(line)
        if not stack and opening and opening["action"] == "begin" and opening["name"] in {"center", "minipage"}:
            block_stack = []
            end = index
            while end < len(lines):
                for env in ENVIRONMENT.finditer(lines[end].split("%", 1)[0]):
                    if env["action"] == "begin":
                        block_stack.append(env["name"])
                    else:
                        assert block_stack.pop() == env["name"]
                end += 1
                if not block_stack:
                    break
            block = lines[index:end]
            block_text = "\n".join(block)
            anchor = FIGURE_START.search(block_text)
            figure = FIGURE_INPUT.search(block_text)
            if anchor and figure:
                intro = []
                if chapter_number == 12 and len(FIGURE_START.findall(block_text)) == 1:
                    context_start = {
                        "fig:wj-twelve-risk-aversion": r"\WJRef{fig:wj-twelve-risk-aversion}{图~}[(b)]",
                        "fig:wj-twelve-two-fund-cases": r"\WJRef{fig:wj-twelve-two-fund-cases}{图~}",
                        "fig:wj-twelve-risk-free-tangency-cases": r"对\WJEqRef{eq:wj-12-risk-free-frontier-variance}",
                    }.get(anchor[1])
                    if context_start:
                        start = next((i for i, text in enumerate(pending) if text.startswith(context_start)), len(pending))
                        intro, pending = pending[start:], pending[:start]
                    else:
                        pending, intro = ch12_figure_intro(pending)
                    if anchor[1] == "fig:wj-twelve-risk-free-efficiency" and prose_weight(pending) < 180:
                        intro = [*pending, *intro]
                        pending = []
                yield from emit(title, pending)
                pending = []
                figure_title = FIGURE_TITLES.get(anchor[1], figure[1].split("_", 1)[-1])
                trailing = []
                if chapter_number == 12 and anchor[1] == "fig:wj-twelve-risk-free-weight-frontier":
                    trailing = lines[end:]
                    end = len(lines)
                with_text = bool(intro or trailing)
                opening = r"\WJSlideFigureWithTextBegin" if with_text else r"\WJSlideFigureBegin"
                closing = r"\WJSlideFigureWithTextEnd" if with_text else r"\WJSlideFigureEnd"
                yield from emit(figure_title, [*intro, opening, *block, closing, *trailing], centered=not with_text)
                index = end
                continue
        for env in ENVIRONMENT.finditer(line.split("%", 1)[0]):
            if env["action"] == "begin":
                stack.append(env["name"])
            else:
                assert stack.pop() == env["name"]
        pending.append(line)
        index += 1
    yield from emit(title, pending)


def slide(title, lines, chapter_number=None, centered=False):
    if not any(line.strip() and not line.lstrip().startswith(("%", r"\Needspace")) for line in lines):
        yield from lines
        return
    factor = ".94" if chapter_number == 12 else ".91"
    if chapter_number == 12 and title.startswith("练习 12."):
        factor = ".98"
    alignment = "c" if centered and chapter_number == 12 else "t"
    yield rf"\begin{{frame}}[allowframebreaks={factor},{alignment}]{{" + title + "}"
    compact = chapter_number == 12 and title in {
        "练习 12.3", "练习 12.9", "练习 12.12", "练习 12.13", "两证券算例与可行集",
        "全局 MVP：拉格朗日法与结论", "含无风险证券的权重空间前沿",
        "两基金分离与个人最优配置", "无风险证券与切点是否存在",
    }
    yield r"\footnotesize" if "补充证明" in title or compact else r"\small"
    if chapter_number == 12:
        yield r"\WJSlideTightSpacing"
        lines = list(ch12_keep_boxes(lines))
    if title == "极限套利和均衡":
        yield r"\tcbset{break at=.72\textheight/.72\textheight/.72\textheight/.72\textheight}"
    hidden_figures = []
    in_solution = False
    for index, line in enumerate(lines):
        if line.startswith(r"\begin{solution}"):
            in_solution = True
        if in_solution and (figure := FIGURE_START.search(line)):
            hidden_figures.append(figure[1])
        if title == "联合正态支付下的均值--方差效用" and line.startswith(
            ("再求一次偏导时", "有了这些偏导，便可逐项判断")
        ):
            yield r"\framebreak"
        if title == "零协方差组合与零贝塔关系" and line.startswith(
            ("由于 MVP 的期望收益率为", "再用 $bc-a^2=d$")
        ):
            yield r"\framebreak"
        if line == r"\WJInputFigure{14_风险分散}":
            yield r"\framebreak"
        if chapter_number == 12 and title == "全局 MVP：拉格朗日法与结论" and line.startswith("在均值式中代入"):
            yield r"\framebreak"
        if chapter_number == 12 and title == "Sharpe 比上界及取等条件" and line.startswith("由 $\\Sigma^{-1/2}$ 对称"):
            yield r"\framebreak"
        if chapter_number == 12 and (
            (title == "练习 12.1 解答" and line.startswith("(c) "))
            or (title == "练习 12.2" and line.startswith(r"\item \textbf{证明与反例}"))
            or (title == "含无风险证券的权重空间前沿" and line.startswith("蓝色直线以"))
        ):
            yield r"\framebreak"
        if title == "正态分布的支付" and line.startswith("接着求市场风险溢价"):
            yield r"\framebreak"
        if title == "练习 13.5 解答" and line.startswith(("记 $\\widetilde q$", "由两只基金的定义")):
            yield r"\framebreak"
        for target in OUTSIDE_HYPERLINKS:
            line = line.replace(rf"\hyperlink{{{target}}}", rf"\WJLink{{{target}}}")
        yield line
        if line == r"\end{solution}":
            for label in hidden_figures:
                yield rf"\WJSlideHiddenFigure{{{label}}}"
            hidden_figures = []
            in_solution = False
    yield r"\end{frame}"


def build(chapter, declarations, body, exercises):
    yield f"% Generated from the full Chapter {chapter.number} handout."
    yield from declarations
    for title, lines in chapter_frames(chapter, body):
        yield from render_frame(title, lines, chapter.number)
        yield ""
    yield r"\subsection{课后习题}"
    for title, lines in exercise_frames(chapter, exercises):
        yield from render_frame(title, lines, chapter.number)
        yield ""


def content_lines(source):
    return [line for line in source.splitlines() if line.strip() and not line.lstrip().startswith("%")]


def content_diff(chapter, declarations, body, exercises, slides):
    """Compare the frame contents with the source, allowing only layout changes."""
    def canonical_links(line):
        for target in OUTSIDE_HYPERLINKS:
            line = line.replace(rf"\WJLink{{{target}}}", rf"\hyperlink{{{target}}}")
        return line

    original = [canonical_links(line) for line in content_lines(body) if line != r"\WJChapterSummary"]
    original += [canonical_links(line) for line in content_lines(exercises) if line not in EXERCISE_WRAPPERS]
    actual = []
    after_frame_start = False
    for line in content_lines(slides):
        frame_start = line.startswith(r"\begin{frame}")
        frame_font = after_frame_start and line in {r"\small", r"\footnotesize"}
        after_frame_start = frame_start
        if frame_start or frame_font or line in SLIDE_WRAPPERS or line in FIGURE_WRAPPERS or line in CH12_LAYOUT_WRAPPERS or line in declarations:
            continue
        if re.fullmatch(r"\\WJSlideHiddenFigure\{[^{}]+\}", line):
            continue
        line = re.sub(r"\\WJSectionLabel(?:\[(?:subsection|subsubsection)\])?\{", r"\\label{", line)
        line = canonical_links(line)
        if line == chapter.review_section:
            continue
        actual.append(re.sub(r"^(\\(?:section|subsection|subsubsection)\*?)\[[^\]]+\]", r"\1", line))
    return list(unified_diff(
        [line + "\n" for line in original], [line + "\n" for line in actual],
        fromfile=f"Chapter {chapter.number} body and exercises", tofile="Beamer frame content",
    ))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check handout content and the cached frames")
    parser.add_argument("--chapter", action="append", type=int, choices=(12, 13, 14), help="generate or check only the selected chapter (repeatable)")
    args = parser.parse_args()
    failed = False
    for chapter in CHAPTERS:
        if args.chapter and chapter.number not in args.chapter:
            continue
        source = chapter.read()
        expected = "\n".join(build(chapter, *source))
        differences = content_diff(chapter, *source, expected)
        if differences:
            sys.stderr.writelines(differences)
            failed = True
            continue

        output = chapter.output
        current = output.read_text() if output.exists() else ""
        if args.check:
            if current != expected:
                sys.stdout.writelines(unified_diff(
                    current.splitlines(True), expected.splitlines(True),
                    fromfile=str(output), tofile=f"current Chapter {chapter.number} TeX",
                ))
                failed = True
            else:
                print(f"第 {chapter.number} 讲 Beamer 生成稿与当前讲义同步")
        elif current != expected:
            output.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=output.parent, delete=False
            ) as stream:
                temporary = Path(stream.name)
                stream.write(expected)
            try:
                temporary.replace(output)
            finally:
                temporary.unlink(missing_ok=True)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
