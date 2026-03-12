/**
 * Marp Renderer Tests
 */

import { describe, it, expect } from "vitest";
import { MarpRenderer } from "./render.js";

describe("MarpRenderer", () => {
  describe("generateMarkdown", () => {
    it("generates Marp frontmatter from meta data", () => {
      // Arrange
      const renderer = new MarpRenderer();
      const slideData = {
        meta: {
          theme: "deskrex",
          header: "テストプレゼンテーション",
          footer: "@deskrex.ai"
        },
        slides: []
      };

      // Act
      const markdown = renderer.generateMarkdown(slideData);

      // Assert
      expect(markdown).toContain("---");
      expect(markdown).toContain('marp: "true"');
      expect(markdown).toContain('theme: "deskrex"');
      expect(markdown).toContain('header: "テストプレゼンテーション"');
      expect(markdown).toContain('footer: "@deskrex.ai"');
    });

    it("generates slide content for title-cover template", () => {
      // Arrange
      const renderer = new MarpRenderer();
      const slideData = {
        meta: { theme: "deskrex" },
        slides: [
          {
            type: "title-cover",
            data: {
              mainTitle: "テストタイトル",
              subtitle: "テストサブタイトル"
            }
          }
        ]
      };

      // Act
      const markdown = renderer.generateMarkdown(slideData);

      // Assert
      expect(markdown).toContain("テストタイトル");
      expect(markdown).toContain("テストサブタイトル");
    });

    it("separates multiple slides with ---", () => {
      // Arrange
      const renderer = new MarpRenderer();
      const slideData = {
        meta: { theme: "deskrex" },
        slides: [
          { type: "title-cover", data: { mainTitle: "スライド1" } },
          { type: "title-cover", data: { mainTitle: "スライド2" } }
        ]
      };

      // Act
      const markdown = renderer.generateMarkdown(slideData);

      // Assert
      const slideBlocks = markdown.split("---").filter(s => s.trim());
      expect(slideBlocks.length).toBeGreaterThanOrEqual(2);
    });
  });

  describe("saveMarkdown", () => {
    it("saves markdown to file", () => {
      // Arrange
      const renderer = new MarpRenderer();
      const slideData = {
        meta: { theme: "deskrex" },
        slides: [{ type: "title-cover", data: { mainTitle: "テスト" } }]
      };
      const testPath = "/tmp/test-slides.marp.md";

      // Act
      const markdown = renderer.generateMarkdown(slideData);
      const savedPath = renderer.saveMarkdown(markdown, testPath);

      // Assert
      expect(savedPath).toBe(testPath);

      // ファイルが存在することを確認
      const fs = require("fs");
      expect(fs.existsSync(testPath)).toBe(true);
      const content = fs.readFileSync(testPath, "utf-8");
      expect(content).toContain("テスト");

      // クリーンアップ
      fs.unlinkSync(testPath);
    });
  });

  describe("renderToHTML", () => {
    it("renders markdown to HTML using marp-cli", () => {
      // Arrange
      const renderer = new MarpRenderer();
      const testMdPath = "/tmp/test-render.marp.md";
      const testHtmlPath = "/tmp/test-render.html";

      const slideData = {
        meta: { theme: "default" },
        slides: [{ type: "title-cover", data: { mainTitle: "HTMLテスト" } }]
      };

      // Act
      const markdown = renderer.generateMarkdown(slideData);
      renderer.saveMarkdown(markdown, testMdPath);
      const result = renderer.renderToHTML(testMdPath, testHtmlPath);

      // Assert
      expect(result).toBe(testHtmlPath);

      // クリーンアップ
      const fs = require("fs");
      if (fs.existsSync(testMdPath)) fs.unlinkSync(testMdPath);
      if (fs.existsSync(testHtmlPath)) fs.unlinkSync(testHtmlPath);
    });
  });
});
