// Card / hero images for blog posts, in the same responsive set Webflow publishes for a CMS image:
// 500 / 800 / 1080 px variants plus the original, sizes="100vw".
import { getImage } from "astro:assets";
import type { ImageMetadata } from "astro";

export async function webflowImageSet(img: ImageMetadata) {
  const widths = [500, 800, 1080].filter((w) => w < img.width);
  const variants = await Promise.all(widths.map((width) => getImage({ src: img, width, format: "jpg", quality: 85 })));
  const srcset = [...variants.map((v, i) => `${v.src} ${widths[i]}w`), `${img.src} ${img.width}w`].join(", ");
  return { src: img.src, srcset, sizes: "100vw" };
}
