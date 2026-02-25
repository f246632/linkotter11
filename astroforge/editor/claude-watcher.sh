#!/bin/bash

# Claude Code Queue Watcher
# This script watches for config generation requests and processes them using Claude Code

QUEUE_DIR="/tmp/astroforge-queue"
REQUESTS_DIR="$QUEUE_DIR/requests"
RESPONSES_DIR="$QUEUE_DIR/responses"
PROCESSED_DIR="$QUEUE_DIR/processed"

# Create directories
mkdir -p "$REQUESTS_DIR" "$RESPONSES_DIR" "$PROCESSED_DIR"

echo "🤖 Claude Code Queue Watcher Started"
echo "   Watching: $REQUESTS_DIR"
echo "   Press Ctrl+C to stop"
echo ""

# Keep track of processed requests
declare -A processed_requests

while true; do
    # Check for new request files
    for request_file in "$REQUESTS_DIR"/*.json; do
        # Skip if no files found
        [ -e "$request_file" ] || continue

        request_id=$(basename "$request_file" .json)
        response_file="$RESPONSES_DIR/${request_id}.yaml"

        # Skip if already processed
        if [ -f "$response_file" ] || [ -n "${processed_requests[$request_id]}" ]; then
            continue
        fi

        echo "📝 New request detected: $request_id"

        # Read the request
        prompt=$(jq -r '.prompt' "$request_file")
        strictness=$(jq -r '.strictness' "$request_file")
        is_demo=$(jq -r '.is_demo' "$request_file")
        languages=$(jq -r '.languages | join(", ")' "$request_file")

        echo "   Prompt: $prompt"
        echo "   Languages: $languages"
        echo "   Strictness: $strictness"
        echo ""

        # Create prompt file for Claude
        prompt_file="/tmp/astroforge-prompt-${request_id}.txt"
        cat > "$prompt_file" << EOF
Generate a complete, valid site_config.yaml file for the ASTROFORGE framework.

USER REQUEST: $prompt

REQUIREMENTS:
- Languages: $languages
- Strictness: $strictness
- Demo mode: $is_demo

You have access to the MCP server 'astroforge-config' which exposes the SiteConfigModel Pydantic schema.

Generate a COMPLETE config with rich Schema.org structured data:

1. site_identity: Complete business information
   - type: Appropriate Schema.org type (Bakery, Restaurant, ProfessionalService, etc.)
   - name, legal_name, description (150-200 words)
   - address: COMPLETE PostalAddress (streetAddress, addressLocality, addressRegion, postalCode, addressCountry)
   - contact_point: COMPLETE ContactPoint (telephone, email, contactType)
   - geo: GPS coordinates if location mentioned
   - hasOfferCatalog: Array of products/services
   - knowsAbout: Array of expertise areas
   - aggregateRating: Rating info if appropriate
   - same_as: Social media URLs
   - Type-specific fields (servesCuisine for Restaurant, openingHours for local businesses)

2. social_profiles: Complete with actual URLs (no nulls)

3. footer: Newsletter configuration with multilingual text

4. navbar_ctas: Primary CTA (and optional secondary)

5. global_nav_links: Context-aware navigation
   - Bakery/Restaurant → home, about, menu, contact
   - Agency → home, about, services (with dropdown), case-studies, contact
   - Shop → home, about, products, contact

6. website_schema: search_url_template, alternate_name

Extract from the prompt:
- Business name (look for "called X", "named Y")
- Business type
- Location (if mentioned)

Output ONLY valid YAML. No explanations, no markdown code blocks, just pure YAML.

Generate the config:
EOF

        echo "🤖 Calling Claude Code to generate config..."

        # Call Claude with the prompt
        claude --dangerously-skip-permissions < "$prompt_file" > "/tmp/astroforge-output-${request_id}.txt" 2>&1

        # Extract YAML from output (remove any explanatory text)
        output_file="/tmp/astroforge-output-${request_id}.txt"

        # Try to extract YAML content
        if grep -q "```yaml" "$output_file"; then
            # Extract from markdown code block
            sed -n '/```yaml/,/```/p' "$output_file" | sed '1d;$d' > "$response_file"
        elif grep -q "project_name:" "$output_file"; then
            # Look for YAML content directly
            sed -n '/project_name:/,/^$/p' "$output_file" > "$response_file"
        else
            # Use the whole output
            cp "$output_file" "$response_file"
        fi

        # Check if we got valid content
        if [ -s "$response_file" ] && grep -q "project_name:" "$response_file"; then
            echo "✅ Config generated successfully!"
            echo "   Saved to: $response_file"

            # Mark as processed
            processed_requests[$request_id]=1

            # Move request to processed
            mv "$request_file" "$PROCESSED_DIR/"

            # Cleanup temp files
            rm -f "$prompt_file" "$output_file"
        else
            echo "❌ Failed to generate valid config"
            echo "   Check output: $output_file"
            rm -f "$response_file"
        fi

        echo ""
    done

    # Wait before checking again
    sleep 2
done
