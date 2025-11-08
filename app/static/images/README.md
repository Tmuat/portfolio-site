# Images Directory

## Structure

Organize your images in this directory:

```
images/
├── favicon.ico          # Browser favicon (32x32 or 16x16)
├── favicon.svg          # Scalable vector favicon
├── og-image.jpg         # Open Graph social share image (1200x630)
├── logo.png             # Your logo
├── hero/                # Hero section images
├── gallery/             # Photo gallery images
└── icons/               # UI icons and graphics
```

## Image Optimization

Always optimize images before adding them to your site:

- **Use WebP format** for photos (better compression than JPEG)
- **Compress images** with tools like:
  - [TinyPNG](https://tinypng.com/) - Online compression
  - [ImageOptim](https://imageoptim.com/) - Mac app
  - [Squoosh](https://squoosh.app/) - Google's web app
- **Provide appropriate sizes** - Don't upload 4K images if you only display thumbnails
- **Use SVG** for logos and icons when possible

## Naming Convention

Use descriptive, lowercase names with hyphens:

- ✅ `hero-background.webp`
- ✅ `service-image-1.jpg`
- ✅ `team-photo-john-smith.jpg`
- ❌ `IMG_1234.JPG`
- ❌ `image1.png`

## Required Images

### Favicon
- **Size:** 32x32 or 16x16 pixels
- **Format:** .ico or .svg
- **Tool:** Use [Favicon.io](https://favicon.io/) to generate from text, image, or emoji

### Open Graph Image (Social Media)
- **Size:** 1200x630 pixels
- **Format:** .jpg or .png
- **Purpose:** Displayed when your site is shared on Facebook, Twitter, LinkedIn, etc.
- **Location:** Save as `og-image.jpg` in this directory
- **Tool:** Use [Canva](https://www.canva.com/) or similar design tool

### Logo
- **Format:** .svg (scalable) or .png with transparent background
- **Sizes:** Provide multiple sizes if using PNG:
  - `logo.svg` (preferred - scales infinitely)
  - `logo-192.png` (192x192 for PWA)
  - `logo-512.png` (512x512 for PWA)

## Testing

After adding images, test:

1. **Favicon:** Check browser tab icon
2. **Open Graph:** Test with [Facebook Sharing Debugger](https://developers.facebook.com/tools/debug/)
3. **Performance:** Check page load speed with [PageSpeed Insights](https://pagespeed.web.dev/)
4. **Responsiveness:** Verify images look good on mobile and desktop

## TODO

- [ ] Generate custom favicon (replace placeholder)
- [ ] Create Open Graph image (1200x630)
- [ ] Add your logo
- [ ] Optimize all images
- [ ] Test Open Graph tags on social media
