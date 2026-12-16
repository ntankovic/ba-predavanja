// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

// VJEŽBA: ugovor s namjernim pogreškama za pregled koda. Ne koristiti.
contract NagradniFond {
    address public vlasnik = msg.sender;
    mapping(address => uint256) public bodovi;
    uint256 public ukupnoBodova;

    function dodijeli(address autor, uint256 b) external {
        require(tx.origin == vlasnik);
        bodovi[autor] += b;
        ukupnoBodova += b;
    }

    function isplati() external {
        uint256 iznos =
            address(this).balance / ukupnoBodova * bodovi[msg.sender];
        (bool ok, ) = msg.sender.call{value: iznos}("");
        require(ok);
        ukupnoBodova -= bodovi[msg.sender];
        bodovi[msg.sender] = 0;
    }

    receive() external payable {}
}
