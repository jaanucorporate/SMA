"""
Stage 4: Social Media Publishing Bridge via Buffer GraphQL API.
Handles automated posting and queueing to LinkedIn, X (Twitter), and Instagram
using a single persistent Buffer API token.
"""

import os
import sys
import json
from typing import List, Dict, Any, Optional
import requests
from dotenv import load_dotenv

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

load_dotenv()

BUFFER_GRAPHQL_ENDPOINT = "https://api.buffer.com"


class BufferPublisher:
    def __init__(self, access_token: Optional[str] = None):
        self.access_token = access_token or os.getenv("BUFFER_ACCESS_TOKEN")
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.access_token}" if self.access_token else "",
            "User-Agent": "MarketingStudioBot/1.0",
        }

    def is_configured(self) -> bool:
        """Checks if a valid Buffer Access Token is available."""
        return bool(self.access_token and self.access_token != "YOUR_BUFFER_TOKEN_HERE")

    def get_account_organizations(self) -> List[Dict[str, str]]:
        """Fetches Buffer account and organization list."""
        if not self.is_configured():
            return []

        query = """
        query GetAccount {
          account {
            id
            email
            organizations {
              id
              name
            }
          }
        }
        """
        try:
            resp = requests.post(
                BUFFER_GRAPHQL_ENDPOINT,
                headers=self.headers,
                json={"query": query},
                timeout=25,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("data", {}).get("account", {}).get("organizations", [])
        except Exception as e:
            print(f"[BufferPublisher] Error querying account: {e}")
        return []

    def query_channels(self) -> Dict[str, Any]:
        """
        Retrieves all connected channels (LinkedIn, X, Instagram, etc.) across
        all organizations in the Buffer account.
        """
        if not self.is_configured():
            return {
                "configured": False,
                "message": "BUFFER_ACCESS_TOKEN not found in .env",
                "channels": [],
            }

        orgs = self.get_account_organizations()
        if not orgs:
            return {
                "configured": True,
                "error": "Failed to fetch Buffer organizations. Check token validity.",
                "channels": [],
            }

        channels_query = """
        query GetChannels($input: ChannelsInput!) {
          channels(input: $input) {
            id
            name
            displayName
            service
            serviceId
            organizationId
          }
        }
        """

        all_channels = []
        try:
            for org in orgs:
                org_id = org["id"]
                resp = requests.post(
                    BUFFER_GRAPHQL_ENDPOINT,
                    headers=self.headers,
                    json={"query": channels_query, "variables": {"input": {"organizationId": org_id}}},
                    timeout=25,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    channels = data.get("data", {}).get("channels", [])
                    for ch in channels:
                        all_channels.append({
                            "organization_id": org_id,
                            "organization_name": org["name"],
                            "channel_id": ch["id"],
                            "channel_name": ch.get("displayName") or ch.get("name"),
                            "service": ch.get("service"),  # e.g., 'linkedin', 'twitter'
                            "service_id": ch.get("serviceId"),
                        })
                else:
                    return {
                        "configured": True,
                        "error": f"Buffer API error HTTP {resp.status_code}: {resp.text}",
                        "channels": [],
                    }
            return {"configured": True, "channels": all_channels}
        except Exception as e:
            return {"configured": True, "error": str(e), "channels": []}

    def publish_campaign(
        self,
        post_text: str,
        instagram_caption: Optional[str] = None,
        twitter_text: Optional[str] = None,
        share_mode: str = "addToQueue",
        image_urls: Optional[List[str]] = None,
        image_url: Optional[str] = None,
        media_pack: Optional[Dict[str, str]] = None,
        video_url: Optional[str] = None,
        document_url: Optional[str] = None,
        document_title: Optional[str] = None,
        thumbnail_url: Optional[str] = None,
        as_draft: bool = False,
        target_service: Optional[str] = None,
        require_media: bool = True,
        due_at: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Schedules or drafts the post to all connected channels (or a specific service like 'linkedin').
        - Supports platform-specific sizing via media_pack (e.g. portrait for Instagram/LinkedIn, landscape for Twitter).
        - Supports: Single Image, Multi-Image Carousel, Video / Reels, and LinkedIn PDF Documents.
        - require_media=True: Rejects text-only dispatches, enforcing visual media on all networks.
        - as_draft=True: Drops into Buffer's draft queue for human 1-click review.
        - as_draft=False: Adds directly to Buffer's active queue scheduled for optimal posting.
        """
        if not self.is_configured():
            print("[BufferPublisher] Running in Dry-Run / Test Mode (No token set).")
            print(f"[+] Post Preview ({len(post_text)} chars):\n{post_text[:200]}...")
            if media_pack:
                print(f"[+] Attached Platform Media Pack: {media_pack}")
            elif image_url or image_urls:
                print(f"[+] Attached Graphic(s): {image_urls or [image_url]}")
            if video_url:
                print(f"[+] Attached Video: {video_url}")
            return [{"status": "simulated", "message": "Dry-run success. Set BUFFER_ACCESS_TOKEN to post live."}]

        channels_info = self.query_channels()
        if channels_info.get("error"):
            err_msg = channels_info["error"]
            print(f"[BufferPublisher] ERROR: {err_msg}")
            return [{
                "status": "auth_error",
                "error": err_msg,
            }]

        channels = channels_info.get("channels", [])

        if not channels:
            print("[BufferPublisher] Notice: No connected social channels found in Buffer account.")
            print("[BufferPublisher] Please connect LinkedIn, X, or Instagram at https://publish.buffer.com/channels")
            return [{
                "status": "pending_channel_connection",
                "message": "Buffer account authenticated, but no social channels (e.g. LinkedIn) are connected yet. Visit https://publish.buffer.com/channels to link one."
            }]

        results = []

        create_post_mutation = """
        mutation CreatePost($input: CreatePostInput!) {
          createPost(input: $input) {
            __typename
            ... on PostActionSuccess {
              post {
                id
                status
              }
            }
            ... on NotFoundError {
              message
            }
            ... on UnauthorizedError {
              message
            }
            ... on UnexpectedError {
              message
            }
            ... on RestProxyError {
              message
            }
            ... on LimitReachedError {
              message
            }
            ... on InvalidInputError {
              message
            }
          }
        }
        """

        for ch in channels:
            service = ch["service"].lower()
            # Filter by service if specified (e.g. only 'linkedin')
            if target_service and service != target_service.lower():
                continue

            # Resolve platform-tailored media URL
            channel_urls = []
            if image_urls:
                channel_urls.extend(image_urls)
            elif media_pack:
                if service in ["twitter", "x"]:
                    selected = media_pack.get("landscape") or media_pack.get("square")
                elif service in ["instagram", "linkedin", "facebook"]:
                    selected = media_pack.get("portrait") or media_pack.get("square")
                else:
                    selected = media_pack.get("square") or media_pack.get("portrait")
                if selected:
                    channel_urls.append(selected)
            elif image_url:
                channel_urls.append(image_url)

            # Enforce mandatory media rule
            if require_media and not channel_urls and not video_url and not document_url:
                results.append({
                    "channel": f"{ch['service']} ({ch['channel_name']})",
                    "status": "rejected",
                    "error": "Mandatory media policy: text-only posts are disallowed. Attach an image or video.",
                })
                continue

            # Instagram requires at least one image or video
            if service == "instagram" and not channel_urls and not video_url:
                results.append({
                    "channel": f"{ch['service']} ({ch['channel_name']})",
                    "status": "skipped",
                    "reason": "Instagram requires media (photos/carousel/video). Text-only posts are not supported by Instagram.",
                })
                continue

            # Skip document posts for channels that don't support PDFs (e.g. Instagram)
            if document_url and service not in ["linkedin", "facebook"]:
                results.append({
                    "channel": f"{ch['service']} ({ch['channel_name']})",
                    "status": "skipped",
                    "reason": f"Document/PDF attachments are not supported on {service}.",
                })
                continue

            input_payload: Dict[str, Any] = {
                "channelId": ch["channel_id"],
                "text": (instagram_caption if (service == "instagram" and instagram_caption) else (twitter_text or (post_text[:275] + "..." if len(post_text) > 280 else post_text) if service in ["twitter", "x"] else (post_text[:490] + "..." if (service == "threads" and len(post_text) > 500) else post_text))),
                "schedulingType": "automatic",
                "saveToDraft": as_draft,
                "mode": share_mode,
            }
            if share_mode == "customScheduled":
                from datetime import datetime, timedelta, timezone
                resolved_due_at = due_at or (datetime.now(timezone.utc) + timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
                input_payload["dueAt"] = resolved_due_at

            # Attach media assets
            assets = []
            metadata: Dict[str, Any] = {}

            # Facebook always requires a post type
            if service == "facebook":
                metadata["facebook"] = {"type": "post"}

            if video_url:
                assets.append({"video": {"url": video_url}})
                if service == "instagram":
                    metadata["instagram"] = {"type": "reel", "shouldShareToFeed": True}
                elif service == "facebook":
                    metadata["facebook"] = {"type": "reel"}
            elif document_url and service == "linkedin":
                assets.append({
                    "document": {
                        "url": document_url,
                        "title": document_title or "Technical Architecture Memo",
                        "thumbnailUrl": channel_urls[0] if channel_urls else document_url,
                    }
                })
            elif channel_urls:
                for u in channel_urls:
                    assets.append({"image": {"url": u}})
                if service == "instagram":
                    metadata["instagram"] = {
                        "type": "post",
                        "shouldShareToFeed": True,
                    }
                elif service == "facebook":
                    metadata["facebook"] = {"type": "post"}

            if assets:
                input_payload["assets"] = assets
            if metadata:
                input_payload["metadata"] = metadata

            try:
                resp = requests.post(
                    BUFFER_GRAPHQL_ENDPOINT,
                    headers=self.headers,
                    json={"query": create_post_mutation, "variables": {"input": input_payload}},
                    timeout=25,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    if "errors" in data and not data.get("data"):
                        results.append({
                            "channel": f"{ch['service']} ({ch['channel_name']})",
                            "status": "error",
                            "error": data["errors"][0].get("message", str(data["errors"])),
                        })
                        continue

                    payload = data.get("data", {}).get("createPost", {})
                    typename = payload.get("__typename")

                    if typename == "PostActionSuccess":
                        post = payload.get("post", {})
                        results.append({
                            "channel": f"{ch['service']} ({ch['channel_name']})",
                            "status": "success",
                            "mode": "draft" if as_draft else "scheduled",
                            "post_id": post.get("id"),
                            "post_status": post.get("status"),
                        })
                    else:
                        error_msg = payload.get("message") or str(payload)
                        results.append({
                            "channel": f"{ch['service']} ({ch['channel_name']})",
                            "status": "error",
                            "error": f"Buffer {typename}: {error_msg}",
                        })
                else:
                    results.append({
                        "channel": f"{ch['service']} ({ch['channel_name']})",
                        "status": "error",
                        "error": f"HTTP {resp.status_code}: {resp.text}",
                    })
            except Exception as e:
                results.append({
                    "channel": f"{ch['service']} ({ch['channel_name']})",
                    "status": "exception",
                    "error": str(e),
                })

        return results


if __name__ == "__main__":
    publisher = BufferPublisher()
    print("Testing Buffer Publisher Module...")
    if publisher.is_configured():
        print("[+] Access token detected. Querying connected channels...")
        res = publisher.query_channels()
        print(json.dumps(res, indent=2))
        if not res.get("channels"):
            print("\n[!] To post live or create drafts:")
            print("1. Open https://publish.buffer.com/channels")
            print("2. Connect your LinkedIn Profile, LinkedIn Company Page, or X profile.")
            print("3. Once connected, your channel ID will appear here automatically.")
    else:
        print("[-] No BUFFER_ACCESS_TOKEN found in .env.")
