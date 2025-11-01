from dotenv import load_dotenv
from livekit import api
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions,function_tool, RunContext,JobContext
from livekit.plugins import (
    aws,
    noise_cancellation,
)
from tools import create_order
import os
from typing import Any
from livekit.protocol.sip import TransferSIPParticipantRequest

load_dotenv()


def load_system_prompt():
    base_dir = os.path.dirname(__file__)  # This gets the folder where agent.py is
    file_path = os.path.join(base_dir, "instructions.txt")
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()
    

class Assistant(Agent):
    def __init__(self,context:JobContext) -> None:
        super().__init__(instructions=load_system_prompt())

    @function_tool()
    async def create_order(
        self,
        context: RunContext,
        items: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Create a new order from a list of items.

        Args:
            items: A list of dictionaries, each representing an ordered item.
                   Required keys: 'product_name', 'quantity'

        Returns:
            A dict with 'order_id' and a success message, or an error message on failure.
        """
        try:
            order_id, _ = create_order(items)
            return {
                "order_id": order_id,
                "message": f"Order {order_id} has been successfully created with {len(items)} item(s)."
            }
        except Exception as e:
            context.logger.error(f"Error creating order: {e}")
            return {
                "error": "Something went wrong while creating the order. Please try again later."
            }

    async def _handle_transfer(self, identity: str, transfer_number: str) -> None:
        """
        Handle the transfer process with department-specific messaging.

        Args:
            identity (str): The participant's identity
            transfer_number (str): The number to transfer to
        """
        await self.session.generate_reply(user_input=f"Transferring you to a human in a moment. Please hold.")
        # await asyncio.sleep(6)
        await self.transfer_call(identity, transfer_number)
    
    def get_caller_identity(self) -> str | None:
        for participant in self.session.participants:
            print(f"Participant: {participant.identity}, Metadata: {participant.metadata}")
            if not participant.is_local:
                return participant.identity  # or participant.metadata
        return None

    @function_tool()
    async def transfer_call(self, ctx: RunContext):
        """Transfer the call to a human agent, called after confirming with the user"""
        print(ctx.userdata)
        transfer_to = "+491724715179"
       
        
        caller_identity = self.get_caller_identity() or "+491701261150"
        
        
        await self._handle_transfer(caller_identity, transfer_to)
        return f"Transferring to human."

async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        llm=aws.realtime.RealtimeModel(voice='tiffany',region='us-east-1'),
        tts=aws.TTS(voice='Matthew',speech_engine="generative",language='en-US')
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            # LiveKit Cloud enhanced noise cancellation
            # - If self-hosting, omit this parameter
            # - For telephony applications, use `BVCTelephony` for best results
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()
   
   


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint,agent_name="alessio-phone-agent"))