# Sample Configurations

This folder contains complete, working example configurations that you can copy and modify for your own projects.

## Contents

```
sample-configs/
├── site_config.yaml          # Site-wide configuration example
└── pages/
    ├── home.yaml             # Homepage with hero, features, testimonials
    ├── services.yaml         # Services page with pricing table
    └── contact.yaml          # Contact page with form and map
```

## How to Use

1. **Copy the entire folder** to `config/<your-project-name>/`
2. **Modify `site_config.yaml`** with your business details
3. **Customize page content** in the `pages/` folder
4. **Run `just web`** to generate your site

## What's Demonstrated

### site_config.yaml
- Basic site identity
- Schema.org configuration for LocalBusiness
- Social profiles setup
- Multilingual support (English + Croatian)
- Navigation structure

### home.yaml
- Hero section with dual CTAs
- Logo cloud for social proof
- Stats counter with animations
- Intro section with image
- Service grid overview
- Testimonial slider
- Call-to-action banner

### services.yaml
- Service grid with detailed descriptions
- Process feature grid
- Pricing table with monthly/yearly toggle
- Multiple pricing tiers

### contact.yaml
- Breadcrumb navigation
- Contact form
- Contact details with address/phone/email
- Business hours with open/closed status
- Map embed
- FAQ section with Schema.org

## Customization Tips

1. **Replace placeholder images** with your actual images
2. **Update all URLs** to match your domain structure
3. **Add/remove languages** as needed
4. **Modify section order** to suit your content hierarchy
5. **Remove unused sections** - not all pages need all components
