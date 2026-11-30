select 'Dipendenti senza reparto' as controllo, count(*) as anomalie
from DIPENDENTE
where id_dipartimento is null;

select 'Dipendenti con reparto inesistente' as controllo, count(*) as anomalie
from DIPENDENTE d
left join DIPARTIMENTO dip on d.id_dipartimento = dip.id_dipartimento
where d.id_dipartimento is not null and dip.id_dipartimento is null;

select 'Stipendi nulli o non positivi' as controllo, count(*) as anomalie
from DIPENDENTE
where stipendio is null or stipendio <= 0;

select 'Email duplicate' as controllo, count(*) as anomalie
from (
    select email
    from DIPENDENTE
    group by email
    having count(*) > 1
) doppioni;

select 'Date di assunzione nel futuro' as controllo, count(*) as anomalie
from DIPENDENTE
where data_assunzione > current_date;

select 'Reparti senza dipendenti' as controllo, count(*) as anomalie
from DIPARTIMENTO dip
left join DIPENDENTE d on d.id_dipartimento = dip.id_dipartimento
where d.id_dipendente is null;
