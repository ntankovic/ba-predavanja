// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

import "./Registar.sol";

// Pokazni ugovor: nasljeđuje Registar i uspoređuje kopiju u memoriji s referencom na pohranu.
contract LokacijePodataka is Registar {
    function preimenujKopiju(uint256 id, string calldata naziv) external samoVlasnik(id) {
        Rad memory kopija = radovi[id];
        kopija.naziv = naziv;          // mijenja samo kopiju; pohrana ostaje ista
    }

    function preimenuj(uint256 id, string calldata naziv) external samoVlasnik(id) {
        Rad storage rad = radovi[id];
        rad.naziv = naziv;             // mijenja zapis u pohrani
    }
}
