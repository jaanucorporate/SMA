"""
Buffer Service: Connects to Buffer GraphQL API to retrieve channels,
queue (scheduled posts), sent timeline with engagement metrics, and drafts.
"""

import os
import json
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime

from app.core import config


class BufferService:
    def __init__(self, access_token: Optional[str] = None):
        self.access_token = access_token or config.BUFFER_ACCESS_TOKEN
        self.endpoint = config.BUFFER_GRAPHQL_ENDPOINT
        self.org_id = config.BUFFER_ORGANIZATION_ID
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.access_token}" if self.access_token else "",
            "User-Agent": "AutonomousMarketingStudio/1.0",
        }

    def is_configured(self) -> bool:
        return bool(self.access_token and self.access_token != "YOUR_BUFFER_TOKEN_HERE")

    def get_channels(self) -> List[Dict[str, Any]]:
        """Retrieves all connected channels in the Buffer organization."""
        if not self.is_configured():
            return []

        query = """
        query GetChannels($input: ChannelsInput!) {
          channels(input: $input) {
            id
            name
            displayName
            service
            serviceId
            avatar
            isQueuePaused
            postingSchedule {
              day
              times
            }
          }
        }
        """
        try:
            resp = requests.post(
                self.endpoint,
                headers=self.headers,
                json={"query": query, "variables": {"input": {"organizationId": self.org_id}}},
                timeout=15,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("data", {}).get("channels", [])
        except Exception as e:
            print(f"[BufferService] Error fetching channels: {e}")
        return []

    def get_all_posts(self) -> List[Dict[str, Any]]:
        """Fetches all posts (queue + sent) with attached engagement metrics."""
        if not self.is_configured():
            return []

        query = """
        query GetPosts($input: PostsInput!) {
          posts(input: $input) {
            edges {
              node {
                id
                status
                channelId
                channelService
                dueAt
                sentAt
                createdAt
                updatedAt
                text
                assets {
                  ... on ImageAsset {
                    id
                    source
                    thumbnail
                    mimeType
                    type
                  }
                  ... on VideoAsset {
                    id
                    source
                    thumbnail
                    mimeType
                    type
                  }
                }
                metrics {
                  name
                  value
                }
              }
            }
          }
        }
        """
        try:
            resp = requests.post(
                self.endpoint,
                headers=self.headers,
                json={
                    "query": query,
                    "variables": {
                        "input": {
                            "organizationId": self.org_id,
                            "filter": {
                                "status": ["scheduled", "draft", "sent", "error", "needs_approval"]
                            }
                        }
                    }
                },
                timeout=15,
            )
            if resp.status_code == 200:
                data = resp.json()
                edges = data.get("data", {}).get("posts", {}).get("edges", [])
                posts = []
                for edge in edges:
                    node = edge.get("node", {})
                    # Parse metric list to key-value dict for easy frontend access
                    metric_dict = {}
                    for m in node.get("metrics") or []:
                        m_name = m.get("name", "").lower().replace(".", "_").replace(" ", "_")
                        metric_dict[m_name] = m.get("value", 0)

                    node["metrics_summary"] = metric_dict
                    node["first_line"] = (node.get("text") or "").split("\n")[0][:120]

                    # Populate clean media_files from assets for frontend rendering
                    media_files = []
                    for a in node.get("assets") or []:
                        m_url = a.get("source") or a.get("thumbnail") or ""
                        if not m_url:
                            continue
                        is_vid = (a.get("type") == "video") or (a.get("mimeType") and "video" in a["mimeType"]) or m_url.endswith(".mp4")
                        media_files.append({
                            "filename": m_url.split("/")[-1] if "/" in m_url else "asset",
                            "path": m_url,
                            "stream_url": m_url,
                            "thumbnail_url": a.get("thumbnail") or m_url,
                            "type": "video" if is_vid else "image",
                            "aspect_label": "Direct Buffer Asset",
                        })
                    node["media_files"] = media_files
                    posts.append(node)
                return posts
            else:
                print(f"[BufferService] Non-200 response: {resp.status_code} {resp.text}")
        except Exception as e:
            print(f"[BufferService] Error fetching posts: {e}")
        return []

    def delete_post(self, post_id: str) -> bool:
        """Deletes a post from Buffer queue."""
        if not self.is_configured():
            return False
        mutation = """
        mutation DeletePost($input: DeletePostInput!) {
          deletePost(input: $input) {
            __typename
            ... on DeletePostSuccess {
              id
            }
            ... on VoidMutationError {
              message
            }
          }
        }
        """
        try:
            resp = requests.post(
                self.endpoint,
                headers=self.headers,
                json={"query": mutation, "variables": {"input": {"id": post_id}}},
                timeout=15,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("data", {}).get("deletePost", {}).get("__typename") == "DeletePostSuccess"
        except Exception as e:
            print(f"[BufferService] Error deleting post {post_id}: {e}")
        return False

    def get_queue(self, channel_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns scheduled posts waiting in the queue."""
        posts = self.get_all_posts()
        queue = [p for p in posts if p.get("status") == "scheduled"]
        if channel_filter and channel_filter != "all":
            queue = [p for p in queue if p.get("channelService") == channel_filter.lower()]
        # Sort by dueAt ascending (soonest first)
        queue.sort(key=lambda x: x.get("dueAt") or "9999")
        return queue

    def get_sent_timeline(self, channel_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns published posts ordered by sentAt descending (newest first)."""
        posts = self.get_all_posts()
        sent = [p for p in posts if p.get("status") in ["sent", "published"] or p.get("sentAt")]
        if channel_filter and channel_filter != "all":
            sent = [p for p in sent if p.get("channelService") == channel_filter.lower()]
        sent.sort(key=lambda x: x.get("sentAt") or x.get("createdAt") or "0000", reverse=True)
        return sent

    def get_analytics(self) -> Dict[str, Any]:
        """Aggregates cross-platform analytics and KPIs."""
        posts = self.get_all_posts()
        channels = self.get_channels()

        total_posts = len(posts)
        scheduled_count = sum(1 for p in posts if p.get("status") == "scheduled")
        sent_count = sum(1 for p in posts if p.get("status") in ["sent", "published"] or p.get("sentAt"))

        total_impressions = 0
        total_reach = 0
        total_reactions = 0
        total_comments = 0
        total_shares = 0
        total_clicks = 0

        channel_stats: Dict[str, Dict[str, Any]] = {}
        for ch in channels:
            svc = ch["service"]
            channel_stats[svc] = {
                "displayName": ch.get("displayName") or ch.get("name"),
                "service": svc,
                "scheduled": 0,
                "sent": 0,
                "impressions": 0,
                "reactions": 0,
                "comments": 0,
                "shares": 0,
            }

        for p in posts:
            svc = p.get("channelService")
            m = p.get("metrics_summary", {})
            imp = m.get("impressions", 0)
            reach = m.get("reach", 0)
            react = m.get("reactions", 0) + m.get("likes", 0)
            comm = m.get("comments", 0)
            shares = m.get("shares", 0)
            clicks = m.get("clicks", 0)

            total_impressions += imp
            total_reach += reach
            total_reactions += react
            total_comments += comm
            total_shares += shares
            total_clicks += clicks

            if svc in channel_stats:
                if p.get("status") == "scheduled":
                    channel_stats[svc]["scheduled"] += 1
                else:
                    channel_stats[svc]["sent"] += 1
                channel_stats[svc]["impressions"] += imp
                channel_stats[svc]["reactions"] += react
                channel_stats[svc]["comments"] += comm
                channel_stats[svc]["shares"] += shares

        return {
            "total_posts": total_posts,
            "scheduled_count": scheduled_count,
            "sent_count": sent_count,
            "total_impressions": total_impressions,
            "total_reach": total_reach,
            "total_reactions": total_reactions,
            "total_comments": total_comments,
            "total_shares": total_shares,
            "total_clicks": total_clicks,
            "channel_stats": list(channel_stats.values()),
        }


# Singleton instance
buffer_service = BufferService()
