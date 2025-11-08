from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from config import settings
import requests
import logging

logger = logging.getLogger(__name__)

class LinkedInPostInput(BaseModel):
    """Input for LinkedIn Post Tool"""
    content: str = Field(..., description="The content to post on LinkedIn")

class LinkedInPostTool(BaseTool):
    name: str = "LinkedIn Post Publisher"
    description: str = "Posts content to LinkedIn using the LinkedIn API"
    args_schema: Type[BaseModel] = LinkedInPostInput
    
    def _run(self, content: str) -> str:
        """
        Post content to LinkedIn
        
        Args:
            content: The post content to publish
            
        Returns:
            Confirmation message with post ID or error
        """
        try:
            access_token = settings.LINKEDIN_ACCESS_TOKEN
            person_id = settings.LINKEDIN_PERSON_ID
            
            if not access_token or not person_id:
                raise ValueError("LinkedIn credentials not configured. Set LINKEDIN_ACCESS_TOKEN and LINKEDIN_PERSON_ID environment variables.")
            
            # LinkedIn API endpoint for creating posts
            url = "https://api.linkedin.com/v2/ugcPosts"
            
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            # Post payload
            payload = {
                "author": f"urn:li:person:{person_id}",
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": content
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 201:
                post_id = response.headers.get('X-RestLi-Id', 'unknown')
                logger.info(f"Successfully posted to LinkedIn. Post ID: {post_id}")
                return f"Successfully posted to LinkedIn. POST_ID: {post_id}"
            else:
                error_msg = f"Failed to post to LinkedIn. Status: {response.status_code}, Error: {response.text}"
                logger.error(error_msg)
                return error_msg
                
        except Exception as e:
            error_msg = f"Error posting to LinkedIn: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return error_msg