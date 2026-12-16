// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

// Isti fond po obrascu provjere-učinci-interakcije.
contract FondIspravljen {
    mapping(address => uint256) public saldo;

    function polozi() external payable {
        saldo[msg.sender] += msg.value;
    }

    function povuci() external {
        uint256 iznos = saldo[msg.sender];
        require(iznos > 0, "nema sredstava");                    // provjere
        saldo[msg.sender] = 0;                                   // učinci
        (bool uspjelo, ) = msg.sender.call{value: iznos}("");   // interakcije
        require(uspjelo, "slanje nije uspjelo");
    }
}
