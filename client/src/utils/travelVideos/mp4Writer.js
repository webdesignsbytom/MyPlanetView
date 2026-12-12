// Mediabunny's MP4 writer (job 8; MPL-2.0, used unchanged: client/THIRD-PARTY-NOTICES.md), the
// parts an H.264 MP4 from a canvas needs, imported by name so the build keeps only them (about
// 55 KB gzipped: a dynamic import of the package itself kept all of it, 211 KB). encodeVideo.js
// loads this module only when a video is made, as a chunk of its own.
export { BufferTarget, CanvasSource, Mp4OutputFormat, Output, QUALITY_HIGH, canEncodeVideo } from 'mediabunny';
