// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

// NAMJERNO RANJIV PRIMJER za nastavu (ponovni ulazak). Ne postavljati izvan lokalnog lanca.
contract FondRanjiv {
    mapping(address => uint256) public saldo;

    function polozi() external payable {
        saldo[msg.sender] += msg.value;
    }

    function povuci() external {
        uint256 iznos = saldo[msg.sender];
        require(iznos > 0, "nema sredstava");
        (bool uspjelo, ) = msg.sender.call{value: iznos}("");   // interakcija prije učinka
        require(uspjelo, "slanje nije uspjelo");
        saldo[msg.sender] = 0;
    }
}
