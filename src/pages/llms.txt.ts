// Dynamic endpoint (not a static public/llms.txt) so it's generated from the
// same config singleton and content as the rest of the site, per
// Skeleton-Build-Spec.md §10. This site is an exact replica of the client's
// Webflow build: its services are static pages (not a CMS collection), so they
// are listed here by their live URLs, as the site's own footer lists them.
import type { APIRoute } from "astro";
import { getSiteInfo } from "../lib/data/site";
import { BLOG_BASE, getAllPosts, postHref } from "../lib/data/blog";
import news from "../data/news.json";

const SERVICES: [string, string][] = [
  ["Equine Wellness Exams", "/services/equine-wellness-examinations-in-gordonsville"],
  ["Vaccinations", "/services/dog-cat-vaccinations-in-gordonsville"],
  ["Sports Medicine", "/services/equine-sports-medicine-gordonsville"],
  ["Diagnostic Laboratory", "/services/pet-laboratory-diagnostics-in-gordonsville"],
  ["Ultrasounds", "/services/equine-ultrasounds-in-gordonsville"],
  ["Digital Radiology", "/services/pet-digital-veterinary-radiology-in-gordonsville"],
  ["Allergy Testing", "/services/equine-allergy-testing-in-gordonsville"],
  ["Ambulatory Medicine", "/services/equine-ambulatory-services-in-gordonsville"],
  ["Reproduction", "/services/equine-reproduction-services-in-gordonsville"],
  ["Gastroscopy & Endoscopy", "/services/equine-gastroscopy-and-endoscopy-in-gordonsville"],
  ["Regenerative Therapies", "/services/equine-regenerative-therapies-in-gordonsville"],
  ["In-House Lab", "/services/equine-in-house-labwork"],
  ["Haul-In Appointments", "/services/equine-haul-in-appointments-in-gordonsville"],
  ["Frozen Semen", "/services/equine-frozen-semen-in-gordonsville"],
  ["Emergency Care (24/7)", "/services/emergency-equine-veterinarians-in-gordonsville"],
  ["On-Site Pharmacy", "/services/on-site-pharmacy"],
  ["Dental Exams", "/services/dental-care/horse-teeth-exams-in-gordonsville"],
  ["Floating Teeth", "/services/dental-care/teeth-floating-in-gordonsville"],
  ["Dental Radiographs", "/services/dental-radiographs-in-gordonsville"],
  ["Dental Surgery", "/services/dental-care/pet-dental-surgery-in-gordonsville"],
];
const RESOURCES: [string, string][] = [
  ["Deworming", "/for-pet-owners/deworming"],
  ["What Is Equine Laminitis?", "/for-pet-owners/what-is-equine-laminitis"],
  ["What Is Equine Colic?", "/for-pet-owners/what-is-equine-colic"],
  ["Is Your Horse Choking?", "/for-pet-owners/is-your-horse-choking"],
  ["Downloadable Forms", "/for-pet-owners/clientforms"],
  ["Online Pharmacy", "/for-pet-owners/online-pharmacy"],
  ["Payment Options", "/payment-options"],
  ["Office Policies", "/office-policies"],
];

export const GET: APIRoute = async ({ site }) => {
  const base = site!;
  const url = (path: string) => new URL(path, base).href;
  const [siteInfo, posts] = await Promise.all([getSiteInfo(), getAllPosts()]);

  const lines: string[] = [];
  lines.push(`# ${siteInfo.practiceName}`);
  lines.push("");
  const summary = siteInfo.businessDescription || `Veterinary practice${siteInfo.cityState ? ` in ${siteInfo.cityState}` : ""}.`;
  const location = siteInfo.address || siteInfo.addressLine2;
  lines.push(`> ${summary}${location ? ` ${location}` : ""}${siteInfo.phoneNumber ? ` · ${siteInfo.phoneNumber}` : ""}`);
  lines.push("");
  lines.push("## Pages");
  lines.push(`- [Home](${url("/")})`);
  lines.push(`- [Meet the Team](${url("/meet-the-team")})`);
  lines.push(`- [Services](${url("/equine-clinic-in-gordonsville")})`);
  lines.push(`- [Testimonials](${url("/testimonials")})`);
  lines.push(`- [Virtual Office Tour](${url("/virtual-office-tour")})`);
  lines.push(`- [Career Opportunities](${url("/career-opportunities-in-gordonsville")})`);
  lines.push(`- [Contact](${url("/contact-us")})`);
  lines.push(`- [Blog and News](${url(BLOG_BASE)})`);
  lines.push("");
  lines.push("## Services");
  for (const [name, path] of SERVICES) lines.push(`- [${name}](${url(path)})`);
  lines.push("");
  lines.push("## For Horse Owners");
  for (const [name, path] of RESOURCES) lines.push(`- [${name}](${url(path)})`);
  lines.push("");
  if (posts.length || news.length) {
    lines.push("## Blog and News");
    for (const post of posts) lines.push(`- [${post.data.name}](${url(postHref(post))})${post.data.postSummary ? `: ${post.data.postSummary}` : ""}`);
    for (const item of news) lines.push(`- [${item.name}](${url(`/news/${item.slug}`)})${item.summary ? `: ${item.summary}` : ""}`);
    lines.push("");
  }

  const body = lines.join("\n").trimEnd() + "\n";
  return new Response(body, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
};
