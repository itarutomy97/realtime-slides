/**
 * Marp Renderer Module
 * JSONからMarp Markdownを生成してHTMLに変換
 */

import Handlebars from "handlebars";
import { execSync } from "child_process";
import { writeFileSync, readFileSync, existsSync, mkdirSync } from "fs";
import { join, dirname } from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

/**
 * Marpレンダラークラス
 */
export class MarpRenderer {
  constructor(options = {}) {
    this.templatesDir = options.templatesDir || join(process.cwd(), "marp-templates/templates");
    this.theme = options.theme || "deskrex";
    this.outputDir = options.outputDir || join(process.cwd(), "output");
    this.outputHTML = options.outputHTML !== false;

    // 出力ディレクトリがなければ作成
    if (!existsSync(this.outputDir)) {
      mkdirSync(this.outputDir, { recursive: true });
    }

    this.templates = new Map();
    this._loadTemplates();
  }

  /**
   * テンプレートをロード
   */
  _loadTemplates() {
    const fs = require("fs");
    const path = require("path");

    if (!existsSync(this.templatesDir)) {
      console.warn(`Templates directory not found: ${this.templatesDir}`);
      return;
    }

    const files = fs.readdirSync(this.templatesDir).filter(f => f.endsWith(".hbs"));

    for (const file of files) {
      const templatePath = path.join(this.templatesDir, file);
      const templateName = path.basename(file, ".hbs");
      const templateContent = fs.readFileSync(templatePath, "utf-8");
      this.templates.set(templateName, Handlebars.compile(templateContent));
    }

    console.log(`Loaded ${this.templates.size} templates`);
  }

  /**
   * スライドJSONからMarp Markdownを生成
   */
  generateMarkdown(slideData) {
    const { meta, slides } = slideData;

    // Frontmatter
    let markdown = this._generateFrontmatter(meta);

    // 各スライドを生成
    for (const slide of slides) {
      const template = this.templates.get(slide.type);
      if (template) {
        const slideContent = template(slide.data);
        markdown += slideContent + "\n\n---\n\n";
      } else {
        console.warn(`Template not found: ${slide.type}`);
      }
    }

    return markdown;
  }

  /**
   * Frontmatterを生成
   */
  _generateFrontmatter(meta) {
    const frontmatter = {
      marp: true,
      theme: meta.theme || this.theme,
      size: meta.size || "16:9",
      paginate: meta.paginate !== false,
      header: meta.header || "",
      footer: meta.footer || "@deskrex.ai"
    };

    let yaml = "---\n";
    for (const [key, value] of Object.entries(frontmatter)) {
      if (typeof value === "boolean") {
        yaml += `${key}: ${value}\n`;
      } else {
        yaml += `${key}: "${value}"\n`;
      }
    }
    yaml += "---\n\n";

    return yaml;
  }

  /**
   * Markdownをファイルに保存
   */
  saveMarkdown(markdown, outputPath) {
    const path = outputPath || join(this.outputDir, "slides.marp.md");
    writeFileSync(path, markdown, "utf-8");
    return path;
  }

  /**
   * MarkdownをHTMLに変換
   */
  renderToHTML(markdownPath, htmlPath) {
    const output = htmlPath || markdownPath.replace(".md", ".html");

    try {
      execSync(
        `npx @marp-team/marp-cli "${markdownPath}" --html --output "${output}"`,
        { stdio: "inherit" }
      );
      return output;
    } catch (error) {
      console.error("Marp render error:", error.message);
      return null;
    }
  }

  /**
   * スライドJSONからHTMLまで一括生成
   */
  render(slideData, options = {}) {
    const { markdownPath, htmlPath } = options;

    // Markdown生成
    const markdown = this.generateMarkdown(slideData);
    const mdPath = this.saveMarkdown(markdown, markdownPath);
    console.log(`Markdown saved: ${mdPath}`);

    // HTML生成
    if (this.outputHTML) {
      const htmlOutputPath = this.renderToHTML(mdPath, htmlPath);
      if (htmlOutputPath) {
        console.log(`HTML rendered: ${htmlOutputPath}`);
        return { markdown: mdPath, html: htmlOutputPath };
      }
    }

    return { markdown: mdPath, html: null };
  }

  /**
   * スライドJSONを更新（差分のみ）
   */
  updateSlide(slideData) {
    return this.render(slideData);
  }
}

/**
 * スライド管理クラス（リアルタイム更新用）
 */
export class SlideManager {
  constructor(options = {}) {
    this.renderer = new MarpRenderer(options);
    this.currentSlides = { meta: {}, slides: [] };
    this.slidesPath = join(options.outputDir || "./output", "slides.json");
  }

  /**
   * スライドを追加
   */
  addSlide(slide) {
    this.currentSlides.slides.push(slide);
    this.save();
    return this.renderer.render(this.currentSlides);
  }

  /**
   * スライドを更新
   */
  updateSlide(index, slide) {
    if (index >= 0 && index < this.currentSlides.slides.length) {
      this.currentSlides.slides[index] = slide;
      this.save();
      return this.renderer.render(this.currentSlides);
    }
    return null;
  }

  /**
   * スライドを削除
   */
  removeSlide(index) {
    if (index >= 0 && index < this.currentSlides.slides.length) {
      this.currentSlides.slides.splice(index, 1);
      this.save();
      return this.renderer.render(this.currentSlides);
    }
    return null;
  }

  /**
   * スライドJSONを保存
   */
  save() {
    writeFileSync(this.slidesPath, JSON.stringify(this.currentSlides, null, 2));
  }

  /**
   * スライドJSONを読み込み
   */
  load() {
    if (existsSync(this.slidesPath)) {
      const data = readFileSync(this.slidesPath, "utf-8");
      this.currentSlides = JSON.parse(data);
    }
    return this.currentSlides;
  }
}

// CLI実行用
if (import.meta.url === `file://${process.argv[1]}`) {
  const exampleData = {
    meta: {
      theme: "deskrex",
      header: "リアルタイムスライド生成",
      footer: "@deskrex.ai"
    },
    slides: [
      {
        type: "title-cover",
        data: {
          mainTitle: "AIでリアルタイムスライド生成",
          subtitle: "Groq + FLUX.2 + Marp"
        }
      }
    ]
  };

  const renderer = new MarpRenderer();
  renderer.render(exampleData);
}
