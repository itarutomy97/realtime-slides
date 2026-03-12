/**
 * Real-time Slides API Server
 * WebSocketでスライド更新を受け取り、リアルタイムでMarpレンダリング
 */

import express from "express";
import { WebSocketServer } from "ws";
import { createServer } from "http";
import { MarpRenderer, SlideManager } from "../marp/render.js";
import { join } from "path";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const server = createServer(app);
const wss = new WebSocketServer({ server });

const PORT = process.env.PORT || 3000;
const MARPPORT = process.env.MARPPORT || 8080;

// Marpレンダラー初期化
const slideManager = new SlideManager({
  outputDir: join(process.cwd(), "output")
});

// 既存スライドがあればロード
slideManager.load();

// ミドルウェア
app.use(express.json());
app.use(express.static(join(process.cwd(), "output")));

/**
 * ヘルスチェック
 */
app.get("/health", (req, res) => {
  res.json({ status: "ok", slidesCount: slideManager.currentSlides.slides.length });
});

/**
 * 現在のスライド一覧を取得
 */
app.get("/api/slides", (req, res) => {
  res.json(slideManager.currentSlides);
});

/**
 * スライドを追加
 */
app.post("/api/slides", async (req, res) => {
  try {
    const slide = req.body;
    const result = slideManager.addSlide(slide);

    // クライアントにブロードキャスト
    broadcast({
      type: "slideAdded",
      slide,
      result
    });

    res.json({ success: true, result });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * スライドを更新
 */
app.put("/api/slides/:index", async (req, res) => {
  try {
    const index = parseInt(req.params.index);
    const slide = req.body;
    const result = slideManager.updateSlide(index, slide);

    if (!result) {
      return res.status(404).json({ error: "Slide not found" });
    }

    broadcast({
      type: "slideUpdated",
      index,
      slide,
      result
    });

    res.json({ success: true, result });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * スライドを削除
 */
app.delete("/api/slides/:index", (req, res) => {
  try {
    const index = parseInt(req.params.index);
    const result = slideManager.removeSlide(index);

    if (!result) {
      return res.status(404).json({ error: "Slide not found" });
    }

    broadcast({
      type: "slideRemoved",
      index,
      result
    });

    res.json({ success: true, result });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * 全スライドを置換
 */
app.put("/api/slides", async (req, res) => {
  try {
    const { meta, slides } = req.body;
    slideManager.currentSlides = { meta: meta || {}, slides: slides || [] };
    slideManager.save();
    const result = slideManager.renderer.render(slideManager.currentSlides);

    broadcast({
      type: "slidesReplaced",
      data: slideManager.currentSlides,
      result
    });

    res.json({ success: true, result });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

/**
 * WebSocket接続
 */
wss.on("connection", (ws) => {
  console.log("Client connected");

  // 現在のスライドを送信
  ws.send(JSON.stringify({
    type: "init",
    slides: slideManager.currentSlides
  }));

  ws.on("message", async (message) => {
    try {
      const data = JSON.parse(message);

      switch (data.type) {
        case "addSlide":
          const addResult = slideManager.addSlide(data.slide);
          broadcast({ type: "slideAdded", slide: data.slide, result: addResult });
          break;

        case "updateSlide":
          const updateResult = slideManager.updateSlide(data.index, data.slide);
          broadcast({ type: "slideUpdated", index: data.index, result: updateResult });
          break;

        case "deleteSlide":
          const deleteResult = slideManager.removeSlide(data.index);
          broadcast({ type: "slideRemoved", index: data.index, result: deleteResult });
          break;

        default:
          ws.send(JSON.stringify({ error: "Unknown message type" }));
      }
    } catch (error) {
      ws.send(JSON.stringify({ error: error.message }));
    }
  });

  ws.on("close", () => {
    console.log("Client disconnected");
  });
});

/**
 * 全クライアントにブロードキャスト
 */
function broadcast(data) {
  const message = JSON.stringify(data);
  wss.clients.forEach((client) => {
    if (client.readyState === 1) { // OPEN
      client.send(message);
    }
  });
}

/**
 * サーバー起動
 */
server.listen(PORT, () => {
  console.log(`🚀 Real-time Slides API Server running on http://localhost:${PORT}`);
  console.log(`📄 Slides served from: ${join(process.cwd(), "output")}`);
  console.log(`🔌 WebSocket ready for connections`);
});
