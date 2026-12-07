import asyncio

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.task import PipelineParams
from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.services.kokoro.tts import KokoroTTSService
from pipecat.services.ollama.llm import OLLamaLLMService
from pipecat.services.whisper.stt import WhisperSTTService, Model
from pipecat.transports.local.audio import (
    LocalAudioTransport,
    LocalAudioTransportParams,
)
from pipecat.turns.user_mute import AlwaysUserMuteStrategy
from pipecat.workers.runner import WorkerRunner

#import numpy as np
#from ollama import AsyncClient


async def main():
    transport = LocalAudioTransport( #declare the ability to receive and send audio w/ pipecat
        LocalAudioTransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True
        )
    )

    #Set Whisper Speech To Text settings
    stt = WhisperSTTService(
        device="cpu",
        compute_type="int8",
        settings=WhisperSTTService.Settings(model=Model.BASE),
        ttfs_p99_latency=4.0,
    )

    #Set Ollama LLM settings
    llm = OLLamaLLMService(
        base_url="http://localhost:11434/v1",                       #URL for model to run from
        settings=OLLamaLLMService.Settings(model="llama3.2:3b")    #Select Ollama Model to use
    )

    #Set Kokoro Text To Speech Settings
    tts = KokoroTTSService(
        settings=KokoroTTSService.Settings(voice="af_heart")
    )

    #Our message String that plugs into the Ollama Model
    #This is where we would need to load Campus Data into to use functionally in the model
    messages = [
        {
            "role": "system",
            "content": "You are a helpful voice assistant. Keep replies short "
                       "and conversational, with no markdown or special characters."
        }
    ]

    #Generate LLM model context for conversations
    context = LLMContext(messages)

    #Compiles the context (created initially then logs the conversation feeding back into the model)
    #With the user_params which has SileroVADAnalyzer interpreting audio from speech and noise
    context_aggregator = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            vad_analyzer=SileroVADAnalyzer(),
            user_mute_strategies=[AlwaysUserMuteStrategy()],
        )
    )

    #Create our pipeline of functions to call in order
    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            context_aggregator.user(),
            llm,
            tts,
            transport.output(),
            context_aggregator.assistant()
        ]
    )

    #setup task to run through pipeline
    task = PipelineWorker(pipeline, params=PipelineParams())
    await WorkerRunner().run(task)


if __name__ == "__main__":
    asyncio.run(main())