from ..textract_client import BlockDict, BlockDictKeys
from .block import Block

__all__ = ["BlockFactory"]


class BlockFactory:
    @staticmethod
    def make(blocks: list[BlockDict]) -> list[Block]:
        block_map = {block[BlockDictKeys.ID]: block for block in blocks}  # type: ignore
        return [Block(block, block_map) for block in blocks]
