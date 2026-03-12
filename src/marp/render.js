/**
 * Marp Renderer
 * Generates Markdown from JSON slide data and renders to HTML
 */

import fs from "fs";
import { execSync } from "child_process";
import path from "path";

export class MarpRenderer {
  constructor() {
    this.templatesDir = path.join(process.cwd(), "marp-templates", "templates");
  }

  /**
   * Generate Marp Markdown from slide data
   * @param {Object} slideData - { meta: {...}, slides: [...] }
   * @returns {string} Markdown content
   */
  generateMarkdown(slideData) {
    const { meta, slides } = slideData;

    // Generate frontmatter
    let markdown = this._generateFrontmatter(meta);

    // Generate slides
    for (const slide of slides) {
      markdown += "\n\n" + this._generateSlide(slide);
      markdown += "\n\n---";
    }

    return markdown;
  }

  /**
   * Generate Marp frontmatter
   */
  _generateFrontmatter(meta) {
    const { theme = "default", header = "", footer = "" } = meta;

    let frontmatter = "---\n";
    frontmatter += 'marp: "true"\n';
    frontmatter += `theme: "${theme}"\n`;

    if (header) {
      frontmatter += `header: "${header}"\n`;
    }
    if (footer) {
      frontmatter += `footer: "${footer}"\n`;
    }

    frontmatter += "---";
    return frontmatter;
  }

  /**
   * Generate a single slide
   */
  _generateSlide(slide) {
    const { type, data } = slide;

    switch (type) {
      case "title-cover":
        return this._generateTitleCover(data);
      case "section-divider":
        return this._generateSectionDivider(data);
      case "bullet-points":
        return this._generateBulletPoints(data);
      case "centered-image":
        return this._generateCenteredImage(data);
      case "two-column":
        return this._generateTwoColumn(data);
      default:
        return `# Unknown type: ${type}\n\n${JSON.stringify(data, null, 2)}`;
    }
  }

  /**
   * Generate title cover slide
   */
  _generateTitleCover(data) {
    const { mainTitle, subtitle } = data;
    let content = "";

    if (mainTitle) {
      content += `# ${mainTitle}\n`;
    }
    if (subtitle) {
      content += `## ${subtitle}\n`;
    }

    return content.trim();
  }

  /**
   * Generate section divider slide
   */
  _generateSectionDivider(data) {
    const { title, subtitle } = data;
    let content = "";

    if (title) {
      content += `# ${title}\n`;
    }
    if (subtitle) {
      content += `## ${subtitle}\n`;
    }

    return content.trim();
  }

  /**
   * Generate bullet points slide
   */
  _generateBulletPoints(data) {
    const { title, points = [] } = data;
    let content = "";

    if (title) {
      content += `# ${title}\n\n`;
    }

    for (const point of points) {
      content += `- ${point}\n`;
    }

    return content.trim();
  }

  /**
   * Generate centered image slide
   */
  _generateCenteredImage(data) {
    const { title, image, description } = data;
    let content = "";

    if (title) {
      content += `# ${title}\n\n`;
    }

    if (image?.src) {
      content += `<div align="center">\n\n`;
      content += `<img src="${image.src}" alt="${image.alt || "Image"}" style="max-height: 60%; width: auto;" />\n\n`;
      content += `</div>\n\n`;
    }

    if (description) {
      content += `<div align="center">\n\n`;
      content += `${description}\n\n`;
      content += `</div>\n\n`;
    }

    return content.trim();
  }

  /**
   * Generate two column slide
   */
  _generateTwoColumn(data) {
    const { title, leftTitle, leftPoints = [], rightTitle, rightPoints = [] } = data;
    let content = "";

    if (title) {
      content += `# ${title}\n\n`;
    }

    content += `<div class="columns">\n\n`;

    content += `## ${leftTitle || "Left"}\n\n`;
    for (const point of leftPoints) {
      content += `- ${point}\n`;
    }

    content += `---\n\n`; // Separator between columns

    content += `## ${rightTitle || "Right"}\n\n`;
    for (const point of rightPoints) {
      content += `- ${point}\n`;
    }

    content += `</div>\n\n`;

    return content.trim();
  }

  /**
   * Save markdown to file
   * @param {string} markdown - Markdown content
   * @param {string} outputPath - Output file path
   * @returns {string} Saved file path
   */
  saveMarkdown(markdown, outputPath) {
    const dir = path.dirname(outputPath);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }
    fs.writeFileSync(outputPath, markdown, "utf-8");
    return outputPath;
  }

  /**
   * Render markdown to HTML using marp-cli
   * @param {string} markdownPath - Path to markdown file
   * @param {string} htmlPath - Output HTML path
   * @returns {string} Generated HTML file path
   */
  renderToHTML(markdownPath, htmlPath) {
    const cmd = `npx @marp-team/marp-cli@latest "${markdownPath}" --no-stdin -o "${htmlPath}"`;
    execSync(cmd, { stdio: "pipe" });
    return htmlPath;
  }
}
