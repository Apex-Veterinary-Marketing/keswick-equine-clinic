// Site-wide config — NOT a content collection. Webflow models this as two
// CMS collections (Practice Information, Practice Social Links) but both
// are effectively singletons, not repeatable content. See
// Skeleton-Build-Spec.md §4.2. Per-client values get filled in here (or in
// a sibling .json this module imports) during client intake.
//
// NOTE (2026-09-08): direct social-profile links used to live here as a
// plain array (`socialLinks`). They're now their own real content
// collection (src/content/social-links/, accessed via
// getAllSocialLinks()) so each platform's icon renders from the inline-SVG
// library in src/lib/icons/social.ts instead of a name string — see
// content.config.ts. googleReviewsLink/facebookReviewsLink/yelpReviewLink
// below are a different thing (review-platform CTA links used by
// ReputationWidget), unaffected by that move.

export interface SiteInfo {
  practiceName: string;
  // The number SHOWN everywhere. Every tel: link dials callTrackingNumber when
  // set, else this — always build links with phoneHref() from
  // src/lib/utils/phone.ts, never by hand (check:links enforces one number).
  phoneNumber?: string;
  callTrackingNumber?: string; // e.g. "+18635914728" — dialed, never displayed
  email?: string;
  address?: string; // street line — see showStreetAddress
  addressLine2?: string; // "City, ST 00000"
  addressLocality?: string; // city, for the schema PostalAddress
  addressRegion?: string; // state, e.g. "FL"
  postalCode?: string;
  addressLink?: string;
  // Publish the street address? Defaults to true, or to FALSE when mobileVet
  // is true (a mobile/home-based business usually works from a private home).
  // When false, getSiteInfo() drops address, addressLink and mapEmbedLink, so
  // no component, page or schema node can leak it; city/ZIP stay.
  // Confirm with the client at intake — never publish a home address by default.
  showStreetAddress?: boolean;
  mobileVet?: boolean;
  serviceAreaOfCoverage?: string; // comma-separated cities; becomes schema areaServed
  // Primary booking action — every "book" CTA (header button, service pages'
  // closing block, CTA bands) reads these instead of hard-coding a route.
  bookingUrl?: string;
  bookingLabel?: string;
  businessDescription?: string; // one or two plain sentences for the schema Business node
  // Machine-readable hours for schema (hours above is display HTML), e.g.
  // [{ dayOfWeek: ["Monday","Tuesday"], opens: "08:00", closes: "18:00" }]
  openingHoursSpecification?: { dayOfWeek: string[]; opens: string; closes: string }[];
  hours?: string; // rich text/HTML — formatted hours table, not a plain string
  afterHours?: string; // rich text/HTML
  mapEmbedLink?: string;
  googleReviewsLink?: string;
  facebookReviewsLink?: string;
  yelpReviewLink?: string;
  googleRating?: number; // static fallback shown until googleWidgetId is configured
  googleReviewCount?: number;
  logoColor?: string; // asset path
  logoWhite?: string; // asset path
  footerAbout?: string; // ~160-char practice blurb, Footer's About Us column
  cityState?: string; // "[CITY, ST]" display string
  googleWidgetId?: string;
  gtmId?: string; // Google Tag Manager container id (rendered by GoogleTagManager.astro); from the live site's head custom code
  metaPixelId?: string; // Meta (Facebook) Pixel id, from the live site's head custom code
  // UserWay accessibility-widget account id. Optional override only — leave
  // unset to use the agency's own company-wide account (E6izlREqK3, baked
  // into AccessibilityWidget.astro as the default); set this only if a
  // specific client needs their own separate UserWay account.
  userwayAccountId?: string;
  url?: string; // site's canonical origin, e.g. "https://example.com" — the SINGLE
  // place the domain is configured. astro.config.mjs imports this file directly
  // and sets Astro's `site` from this field, so canonical URLs, OG/Twitter tags,
  // and the sitemap all derive from it automatically — never hard-code the
  // domain anywhere else. MUST be the real production domain (no trailing
  // slash) before launch, or canonical/sitemap URLs will point at the
  // placeholder below.
  // Schema.org @type for the site-wide Business node (see Skeleton-Build-Spec.md
  // §9/§14 item 8). Set it from intake — defaults to "VeterinaryCare", but a
  // non-clinic client (trainer, groomer, boarding) is NOT VeterinaryCare:
  // use e.g. ["LocalBusiness", "ProfessionalService"]. A mobile business
  // also sets mobileVet + serviceAreaOfCoverage (→ areaServed).
  businessSchemaType?: string | string[];
}

// Imported from the live Webflow site (www.keswickequineclinic.com). This 2021 build has no
// Practice Information CMS collection: values come from the published pages (homepage
// "Call Or Visit Us Today!" block, footer, map embed) and the site's head custom code (GTM).
export const siteInfo: SiteInfo = {
  practiceName: "Keswick Equine Clinic",
  // Visible number; every tel: link dials callTrackingNumber. The practice's call-tracking line is
  // the same number it publishes (confirmed 2026-12-02), so the shown and dialed numbers match.
  phoneNumber: "(540) 832-3030",
  callTrackingNumber: "+15408323030",
  email: "office@keswickequineclinic.com",
  // No street address is published on the live site (only the map pin); city/state only.
  addressLine2: "Gordonsville, VA",
  addressLocality: "Gordonsville",
  addressRegion: "VA",
  cityState: "Gordonsville, VA",
  addressLink: "https://goo.gl/maps/1KBy8ZbbfWrmA1pD8",
  serviceAreaOfCoverage: "Gordonsville, VA and surrounding areas",
  bookingUrl: "/contact-us",
  bookingLabel: "Contact Us",
  hours: "<p>Monday - Friday (7:30AM to 4:30PM)<br><br>Doctors are on call 24/7, 365 days</p>",
  openingHoursSpecification: [
    { dayOfWeek: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], opens: "07:30", closes: "16:30" },
  ],
  mapEmbedLink: "https://www.google.com/maps/embed?pb=!1m14!1m8!1m3!1d1569.1279963599031!2d-78.1915919!3d38.1342401!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x89b40952020d71fb%3A0x46d0c1cb8044f410!2sKeswick%20Equine%20Clinic!5e0!3m2!1sen!2sgt!4v1639635257338!5m2!1sen!2sgt",
  googleReviewsLink: "https://www.google.com/search?q=Keswick+Equine+Clinic#lrd=0x89b40952020d71fb:0x46d0c1cb8044f410,3,,,,",
  facebookReviewsLink: "https://web.facebook.com/keswickequineclinic/",
  yelpReviewLink: "https://www.yelp.com/biz/keswick-equine-clinic-gordonsville-2",
  googleWidgetId: "ChIJ-3ENAlIJtIkREPREgMvB0EY",
  footerAbout: "Keswick Equine Clinic provides high-touch, quality equine care in Gordonsville, VA and the surrounding areas, with doctors on call 24/7, 365 days.",
  businessDescription: "Owner-operated equine veterinary clinic in Gordonsville, Virginia offering ambulatory, haul-in, sports medicine, reproduction and 24/7 emergency care for horses.",
  gtmId: "GTM-N66MW5KF",
  url: "https://www.keswickequineclinic.com",
  businessSchemaType: "VeterinaryCare",
  logoColor: "/images/site/400_new_logo.jpg",
  logoWhite: "/images/site/400_new_logo.jpg",
};
